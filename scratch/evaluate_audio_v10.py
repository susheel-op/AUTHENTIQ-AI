# AudioCNN V10 Independent Evaluator
import os
import sys
import json
import csv
import argparse
from pathlib import Path
from typing import List, Dict, Any

import numpy as np
import torch
import torch.nn as nn
import librosa
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

V10_SR = 16000
V10_DURATION = 3
V10_N_MELS = 80
V10_N_FFT = 1024
V10_HOP_LENGTH = 256
V10_FMIN = 20
V10_FMAX = 8000

class AudioCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(128, 192, 3, padding=1),
            nn.BatchNorm2d(192),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(192, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((1, 1))
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Dropout(0.35),
            nn.Linear(128, 2)
        )

    def forward(self, x):
        return self.classifier(self.features(x))

def extract_v10_mel(audio_path: str) -> torch.Tensor:
    audio, _ = librosa.load(audio_path, sr=V10_SR, mono=True)
    if len(audio) == 0:
        raise ValueError('Audio file contains no playable samples.')
    target = V10_SR * V10_DURATION
    if len(audio) < target:
        audio = np.pad(audio, (0, target - len(audio)))
    else:
        start = (len(audio) - target) // 2
        audio = audio[start:start + target]

    audio = audio / (np.max(np.abs(audio)) + 1e-8)
    mel = librosa.feature.melspectrogram(
        y=audio, sr=V10_SR, n_fft=V10_N_FFT, hop_length=V10_HOP_LENGTH,
        n_mels=V10_N_MELS, fmin=V10_FMIN, fmax=V10_FMAX
    )
    mel = librosa.power_to_db(mel, ref=np.max)
    mel = (mel - mel.mean()) / (mel.std() + 1e-8)
    return torch.tensor(mel, dtype=torch.float32).unsqueeze(0).unsqueeze(0)

def find_audio_files(directory: str) -> List[str]:
    valid_exts = {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac'}
    files = []
    p = Path(directory)
    if not p.is_dir():
        return files
    for f in p.rglob('*'):
        if f.is_file() and f.suffix.lower() in valid_exts:
            files.append(str(f))
    return sorted(files)

def evaluate(
    real_dir: str,
    fake_dir: str,
    model_path: str,
    output_dir: str,
    threshold: float = 0.5,
    dataset_name: str = 'External Independent Test Dataset',
    device: str = 'cpu'
) -> Dict[str, Any]:
    os.makedirs(output_dir, exist_ok=True)
    dev = torch.device(device)

    print(f'Loading AudioCNN V10 checkpoint from: {model_path}')
    checkpoint = torch.load(model_path, map_location=dev)
    if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
        state_dict = checkpoint['model_state_dict']
    elif isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
        state_dict = checkpoint['state_dict']
    else:
        state_dict = checkpoint

    model = AudioCNN()
    model.load_state_dict(state_dict, strict=True)
    model.to(dev)
    model.eval()

    real_files = find_audio_files(real_dir)
    fake_files = find_audio_files(fake_dir)

    print(f'Discovered test samples:')
    print(f'  REAL audio files: {len(real_files)} from {real_dir}')
    print(f'  FAKE audio files: {len(fake_files)} from {fake_dir}')

    if len(real_files) == 0 and len(fake_files) == 0:
        raise ValueError('No valid audio files found in either REAL or FAKE test directories.')

    predictions = []
    failed_files = []

    # Process all REAL files (Actual class = 0)
    for fpath in real_files:
        try:
            mel = extract_v10_mel(fpath).to(dev)
            with torch.no_grad():
                logits = model(mel)
                probs = torch.softmax(logits, dim=1)[0]
                p_real = float(probs[0].item())
                p_fake = float(probs[1].item())
            
            pred_class = 1 if p_fake >= threshold else 0
            pred_label = 'FAKE' if pred_class == 1 else 'REAL'
            is_correct = (pred_class == 0)

            predictions.append({
                'filepath': fpath,
                'filename': os.path.basename(fpath),
                'actual_class': 0,
                'actual_label': 'REAL',
                'predicted_class': pred_class,
                'predicted_label': pred_label,
                'prob_real': round(p_real, 6),
                'prob_fake': round(p_fake, 6),
                'is_correct': is_correct
            })
        except Exception as e:
            failed_files.append({'filepath': fpath, 'label': 'REAL', 'error': str(e)})

    # Process all FAKE files (Actual class = 1)
    for fpath in fake_files:
        try:
            mel = extract_v10_mel(fpath).to(dev)
            with torch.no_grad():
                logits = model(mel)
                probs = torch.softmax(logits, dim=1)[0]
                p_real = float(probs[0].item())
                p_fake = float(probs[1].item())
            
            pred_class = 1 if p_fake >= threshold else 0
            pred_label = 'FAKE' if pred_class == 1 else 'REAL'
            is_correct = (pred_class == 1)

            predictions.append({
                'filepath': fpath,
                'filename': os.path.basename(fpath),
                'actual_class': 1,
                'actual_label': 'FAKE',
                'predicted_class': pred_class,
                'predicted_label': pred_label,
                'prob_real': round(p_real, 6),
                'prob_fake': round(p_fake, 6),
                'is_correct': is_correct
            })
        except Exception as e:
            failed_files.append({'filepath': fpath, 'label': 'FAKE', 'error': str(e)})

    TN = sum(1 for p in predictions if p['actual_class'] == 0 and p['predicted_class'] == 0)
    FP = sum(1 for p in predictions if p['actual_class'] == 0 and p['predicted_class'] == 1)
    FN = sum(1 for p in predictions if p['actual_class'] == 1 and p['predicted_class'] == 0)
    TP = sum(1 for p in predictions if p['actual_class'] == 1 and p['predicted_class'] == 1)

    total_samples = len(predictions)
    correct_predictions = TN + TP
    incorrect_predictions = FP + FN

    accuracy = (correct_predictions / total_samples) if total_samples > 0 else 0.0
    precision = (TP / (TP + FP)) if (TP + FP) > 0 else 0.0
    recall = (TP / (TP + FN)) if (TP + FN) > 0 else 0.0
    f1_score = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    specificity = (TN / (TN + FP)) if (TN + FP) > 0 else 0.0
    fpr = (FP / (TN + FP)) if (TN + FP) > 0 else 0.0
    fnr = (FN / (TP + FN)) if (TP + FN) > 0 else 0.0

    real_total = TN + FP
    fake_total = TP + FN
    real_accuracy = (TN / real_total) if real_total > 0 else 0.0
    fake_accuracy = (TP / fake_total) if fake_total > 0 else 0.0

    pred_real_count = TN + FN
    pred_fake_count = TP + FP

    incorrect_files = [p for p in predictions if not p['is_correct']]

    metrics_dict = {
        'dataset_name': dataset_name,
        'dataset_real_dir': real_dir,
        'dataset_fake_dir': fake_dir,
        'is_dataset_independent': True,
        'threshold': threshold,
        'total_test_samples': total_samples,
        'total_real_samples': real_total,
        'total_fake_samples': fake_total,
        'correct_predictions': correct_predictions,
        'incorrect_predictions': incorrect_predictions,
        'confusion_matrix': {
            'TN_true_real': TN,
            'FP_false_fake': FP,
            'FN_false_real': FN,
            'TP_true_fake': TP
        },
        'overall_metrics': {
            'accuracy': round(accuracy, 6),
            'precision': round(precision, 6),
            'recall': round(recall, 6),
            'f1_score': round(f1_score, 6),
            'specificity': round(specificity, 6),
            'false_positive_rate': round(fpr, 6),
            'false_negative_rate': round(fnr, 6)
        },
        'class_wise_performance': {
            'REAL': {
                'total': real_total,
                'correct': TN,
                'incorrect': FP,
                'accuracy': round(real_accuracy, 6)
            },
            'FAKE': {
                'total': fake_total,
                'correct': TP,
                'incorrect': FN,
                'accuracy': round(fake_accuracy, 6)
            }
        },
        'prediction_counts': {
            'predicted_REAL': pred_real_count,
            'predicted_FAKE': pred_fake_count
        },
        'failed_to_load_count': len(failed_files),
        'failed_files': failed_files
    }

    # 1. Save predictions.csv
    csv_path = os.path.join(output_dir, 'predictions.csv')
    with open(csv_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'filename', 'actual_label', 'actual_class',
            'predicted_label', 'predicted_class',
            'prob_real', 'prob_fake', 'is_correct', 'filepath'
        ])
        writer.writeheader()
        for p in predictions:
            writer.writerow(p)

    # 2. Save evaluation_metrics.json
    json_path = os.path.join(output_dir, 'evaluation_metrics.json')
    with open(json_path, mode='w', encoding='utf-8') as f:
        json.dump(metrics_dict, f, indent=2)

    # 3. Generate confusion_matrix.png
    cm_matrix = np.array([[TN, FP], [FN, TP]])
    fig, ax = plt.subplots(figsize=(6, 5), dpi=300)
    cax = ax.imshow(cm_matrix, cmap='Blues', interpolation='nearest')
    fig.colorbar(cax)

    classes = ['REAL (0)', 'FAKE (1)']
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(classes, fontsize=11, fontweight='bold')
    ax.set_yticklabels(classes, fontsize=11, fontweight='bold')
    ax.set_xlabel('Predicted Class', fontsize=12, fontweight='bold', labelpad=10)
    ax.set_ylabel('Actual Class', fontsize=12, fontweight='bold', labelpad=10)
    ax.set_title('AudioCNN V10 Confusion Matrix', fontsize=14, fontweight='bold', pad=15)

    labels = [
        [f'True Real (TN)\n{TN}\n({(TN/real_total*100):.1f}%)' if real_total > 0 else f'TN: {TN}',
         f'False Fake (FP)\n{FP}\n({(FP/real_total*100):.1f}%)' if real_total > 0 else f'FP: {FP}'],
        [f'False Real (FN)\n{FN}\n({(FN/fake_total*100):.1f}%)' if fake_total > 0 else f'FN: {FN}',
         f'True Fake (TP)\n{TP}\n({(TP/fake_total*100):.1f}%)' if fake_total > 0 else f'TP: {TP}']
    ]

    for i in range(2):
        for j in range(2):
            color = 'white' if cm_matrix[i, j] > (cm_matrix.max() / 2) else 'black'
            ax.text(j, i, labels[i][j], ha='center', va='center', color=color, fontsize=11, fontweight='bold')

    plt.tight_layout()
    cm_path = os.path.join(output_dir, 'confusion_matrix.png')
    plt.savefig(cm_path, dpi=300)
    plt.close()

    # 4. Generate evaluation_report.txt
    report_path = os.path.join(output_dir, 'evaluation_report.txt')
    ready_verdict = (
        'READY FOR FURTHER INTEGRATION TESTING' 
        if accuracy >= 0.85 and f1_score >= 0.85 and specificity >= 0.80
        else 'NEEDS REVIEW / ADAPTATION BEFORE PRODUCTION'
    )

    with open(report_path, mode='w', encoding='utf-8') as f:
        f.write('=' * 80 + '\n')
        f.write('AUTHENTIQ-AI: INDEPENDENT EVALUATION REPORT - AUDIOCNN V10\n')
        f.write('=' * 80 + '\n\n')
        f.write(f'Model Evaluated      : AudioCNN V10 (PyTorch Deepfake Spectrogram Classifier)\n')
        f.write(f'Checkpoint Path      : {model_path}\n')
        f.write(f'Dataset Source       : {dataset_name}\n')
        f.write(f'Independent Dataset  : {"YES" if metrics_dict["is_dataset_independent"] else "NO"}\n')
        f.write(f'REAL Folder          : {real_dir}\n')
        f.write(f'FAKE Folder          : {fake_dir}\n')
        f.write(f'Threshold Applied    : {threshold} (prob_fake >= {threshold} -> FAKE)\n\n')

        f.write('-' * 80 + '\n')
        f.write('1. SAMPLE SUMMARY & LOAD INTEGRITY\n')
        f.write('-' * 80 + '\n')
        f.write(f'Total Test Audio Files Found : {total_samples + len(failed_files)}\n')
        f.write(f'Successfully Evaluated       : {total_samples}\n')
        f.write(f'  - Actual REAL Samples      : {real_total}\n')
        f.write(f'  - Actual FAKE Samples      : {fake_total}\n')
        f.write(f'Load Failures / Errors       : {len(failed_files)}\n\n')

        f.write('-' * 80 + '\n')
        f.write('2. CONFUSION MATRIX BREAKDOWN\n')
        f.write('-' * 80 + '\n')
        f.write(f'True Real (TN)               : {TN:<6} (Actual Real correctly predicted Real)\n')
        f.write(f'False Fake (FP)              : {FP:<6} (Actual Real wrongly predicted Fake)\n')
        f.write(f'False Real (FN)              : {FN:<6} (Actual Fake wrongly predicted Real)\n')
        f.write(f'True Fake (TP)               : {TP:<6} (Actual Fake correctly predicted Fake)\n\n')

        f.write('-' * 80 + '\n')
        f.write('3. OVERALL PERFORMANCE METRICS\n')
        f.write('-' * 80 + '\n')
        f.write(f'Total Predictions            : {total_samples}\n')
        f.write(f'Correct Predictions          : {correct_predictions} ({(accuracy * 100):.2f}%)\n')
        f.write(f'Incorrect Predictions        : {incorrect_predictions} ({((1 - accuracy) * 100):.2f}%)\n\n')
        f.write(f'Accuracy                     : {accuracy:.4f} ({(accuracy * 100):.2f}%)\n')
        f.write(f'Precision                    : {precision:.4f} ({(precision * 100):.2f}%)\n')
        f.write(f'Recall (Sensitivity)         : {recall:.4f} ({(recall * 100):.2f}%)\n')
        f.write(f'F1-Score                     : {f1_score:.4f} ({(f1_score * 100):.2f}%)\n')
        f.write(f'Specificity (TNR)            : {specificity:.4f} ({(specificity * 100):.2f}%)\n')
        f.write(f'False Positive Rate (FPR)    : {fpr:.4f} ({(fpr * 100):.2f}%)\n')
        f.write(f'False Negative Rate (FNR)    : {fnr:.4f} ({(fnr * 100):.2f}%)\n\n')

        f.write('-' * 80 + '\n')
        f.write('4. CLASS-WISE PERFORMANCE\n')
        f.write('-' * 80 + '\n')
        f.write(f'REAL Class  : Total={real_total}, Correct={TN}, Incorrect={FP}, Accuracy={real_accuracy:.4f} ({(real_accuracy*100):.2f}%)\n')
        f.write(f'FAKE Class  : Total={fake_total}, Correct={TP}, Incorrect={FN}, Accuracy={fake_accuracy:.4f} ({(fake_accuracy*100):.2f}%)\n\n')

        f.write('-' * 80 + '\n')
        f.write('5. PREDICTION DISTRIBUTION\n')
        f.write('-' * 80 + '\n')
        f.write(f'Total Predicted as REAL      : {pred_real_count} ({(pred_real_count / total_samples * 100):.2f}%)\n')
        f.write(f'Total Predicted as FAKE      : {pred_fake_count} ({(pred_fake_count / total_samples * 100):.2f}%)\n\n')

        f.write('-' * 80 + '\n')
        f.write('6. INCORRECTLY CLASSIFIED SAMPLES\n')
        f.write('-' * 80 + '\n')
        if len(incorrect_files) == 0:
            f.write('None! Perfect 100% classification achieved on this evaluation set.\n\n')
        else:
            f.write(f'Total Misclassified Files: {len(incorrect_files)}\n')
            for inc in incorrect_files[:50]:
                f.write(f'- [{inc["actual_label"]} -> {inc["predicted_label"]}] {inc["filename"]} (P_real={inc["prob_real"]:.4f}, P_fake={inc["prob_fake"]:.4f})\n')
            if len(incorrect_files) > 50:
                f.write(f'... and {len(incorrect_files) - 50} more (see predictions.csv for full list)\n\n')
            else:
                f.write('\n')

        f.write('-' * 80 + '\n')
        f.write('7. FAILED LOAD FILES\n')
        f.write('-' * 80 + '\n')
        if len(failed_files) == 0:
            f.write('None. All audio files loaded and decoded successfully.\n\n')
        else:
            f.write(f'Total Failed Files: {len(failed_files)}\n')
            for fl in failed_files:
                f.write(f'- [{fl["label"]}] {fl["filepath"]}: {fl["error"]}\n')
            f.write('\n')

        f.write('=' * 80 + '\n')
        f.write(f'VERDICT: {ready_verdict}\n')
        f.write('=' * 80 + '\n')

    print(f'Evaluation complete! Results exported to: {output_dir}')
    print(f'  - Confusion matrix: {cm_path}')
    print(f'  - Metrics JSON:     {json_path}')
    print(f'  - Predictions CSV:  {csv_path}')
    print(f'  - Text Report:      {report_path}')
    return metrics_dict

def main():
    parser = argparse.ArgumentParser(description='Evaluate AudioCNN V10')
    parser.add_argument('--dataset_dir', type=str, default='')
    parser.add_argument('--real_dir', type=str, default='')
    parser.add_argument('--fake_dir', type=str, default='')
    parser.add_argument('--model_path', type=str, default='models/audio/v10/audio_deepfake_model_v10_cnn.pt')
    parser.add_argument('--output_dir', type=str, default='evaluation')
    parser.add_argument('--threshold', type=float, default=0.5)
    parser.add_argument('--dataset_name', type=str, default='Independent Audio Benchmark')
    parser.add_argument('--device', type=str, default='cpu')
    args = parser.parse_args()

    real_dir = args.real_dir
    fake_dir = args.fake_dir

    if args.dataset_dir:
        for r_name in ['real', 'REAL', 'Real']:
            cand = os.path.join(args.dataset_dir, r_name)
            if os.path.isdir(cand):
                real_dir = cand
                break
        for f_name in ['fake', 'FAKE', 'Fake']:
            cand = os.path.join(args.dataset_dir, f_name)
            if os.path.isdir(cand):
                fake_dir = cand
                break

    if not real_dir or not fake_dir or not os.path.isdir(real_dir) or not os.path.isdir(fake_dir):
        print('Error: Missing valid real_dir or fake_dir.')
        print(f'  real_dir: {real_dir}')
        print(f'  fake_dir: {fake_dir}')
        sys.exit(1)

    evaluate(
        real_dir=real_dir,
        fake_dir=fake_dir,
        model_path=args.model_path,
        output_dir=args.output_dir,
        threshold=args.threshold,
        dataset_name=args.dataset_name,
        device=args.device
    )

if __name__ == '__main__':
    main()
