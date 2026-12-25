import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';
import { ForensicReportItem } from '../types';

export async function exportReportToPDF(
  report: ForensicReportItem,
  elementToCapture?: HTMLElement | null
): Promise<void> {
  const sanitizeId = (id: string) => id.replace(/[^a-zA-Z0-9_-]/g, '_');
  const filename = `AUTHENTIQ-AI-Forensic-Report-${sanitizeId(report.reportNumber || report.id)}.pdf`;

  if (elementToCapture) {
    try {
      const canvas = await html2canvas(elementToCapture, {
        scale: 2,
        useCORS: true,
        backgroundColor: '#FFFFFF',
        logging: false,
      });

      const imgData = canvas.toDataURL('image/png');
      const pdf = new jsPDF('p', 'mm', 'a4');
      const pdfWidth = pdf.internal.pageSize.getWidth();
      const pdfHeight = pdf.internal.pageSize.getHeight();

      const imgWidth = pdfWidth;
      const imgHeight = (canvas.height * pdfWidth) / canvas.width;

      let heightLeft = imgHeight;
      let position = 0;

      pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight);
      heightLeft -= pdfHeight;

      while (heightLeft > 0) {
        position = heightLeft - imgHeight;
        pdf.addPage();
        pdf.addImage(imgData, 'PNG', 0, position, imgWidth, imgHeight);
        heightLeft -= pdfHeight;
      }

      pdf.save(filename);
      return;
    } catch (err) {
      console.warn('DOM Canvas PDF export failed, falling back to vector PDF generator:', err);
    }
  }

  // Vector fallback using direct jsPDF API (High-resolution crisp vector rendering)
  const doc = new jsPDF({
    orientation: 'portrait',
    unit: 'mm',
    format: 'a4',
  });

  const pageWidth = doc.internal.pageSize.getWidth();

  // Header Banner
  doc.setFillColor(10, 37, 64); // Dark Navy #0A2540
  doc.rect(0, 0, pageWidth, 28, 'F');

  doc.setTextColor(255, 255, 255);
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(15);
  doc.text('AUTHENTIQ AI — FORENSIC CERTIFICATE OF ANALYSIS', 14, 15);

  doc.setFont('helvetica', 'normal');
  doc.setFontSize(9);
  doc.setTextColor(0, 212, 178); // Cyan Accent #00D4B2
  doc.text('Cryptographically Traceable Forensic Platform & Multimodal Integrity Verification', 14, 22);

  // Report Title & Metadata Section
  let y = 38;

  doc.setFont('helvetica', 'bold');
  doc.setFontSize(13);
  doc.setTextColor(15, 23, 42); // Heading dark
  doc.text(report.title, 14, y);

  y += 7;
  doc.setFont('helvetica', 'normal');
  doc.setFontSize(9.5);
  doc.setTextColor(100, 116, 139);
  doc.text(`Report Ref: ${report.reportNumber}   |   Issued: ${report.generatedDate}`, 14, y);

  y += 9;
  doc.setLineWidth(0.5);
  doc.setDrawColor(226, 232, 240);
  doc.line(14, y, pageWidth - 14, y);

  // Main Verdict Card Box
  y += 7;
  const isAuthentic = report.verdict === 'REAL / AUTHENTIC' || report.verdict === 'Authentic';
  doc.setFillColor(isAuthentic ? 240 : 254, isAuthentic ? 253 : 242, isAuthentic ? 244 : 242);
  doc.setDrawColor(isAuthentic ? 187 : 254, isAuthentic ? 247 : 202, isAuthentic ? 208 : 202);
  doc.roundedRect(14, y, pageWidth - 28, 22, 3, 3, 'FD');

  doc.setFont('helvetica', 'bold');
  doc.setFontSize(11);
  doc.setTextColor(isAuthentic ? 22 : 220, isAuthentic ? 101 : 38, isAuthentic ? 52 : 38);
  doc.text(`ANALYSIS VERDICT: ${report.verdict.toUpperCase()}`, 20, y + 10);

  doc.setFontSize(13);
  doc.text(`Confidence Score: ${report.confidenceScore}%`, pageWidth - 70, y + 13);

  // Evidence Details Table
  y += 30;
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(10.5);
  doc.setTextColor(15, 23, 42);
  doc.text('EVIDENCE SPECIFICATIONS & PROVENANCE', 14, y);

  y += 5;
  doc.setFillColor(248, 250, 252);
  doc.rect(14, y, pageWidth - 28, 38, 'F');
  doc.setDrawColor(226, 232, 240);
  doc.rect(14, y, pageWidth - 28, 38, 'S');

  doc.setFont('helvetica', 'bold');
  doc.setFontSize(8.5);
  doc.setTextColor(71, 85, 105);

  doc.text('Target File:', 18, y + 8);
  doc.text('Media Modality:', 18, y + 17);
  doc.text('Status:', 18, y + 26);

  doc.text('Analyst / Plan:', 110, y + 8);
  doc.text('Execution Engine:', 110, y + 17);
  doc.text('SHA-256 Checksum:', 18, y + 33);

  doc.setFont('helvetica', 'normal');
  doc.setTextColor(15, 23, 42);
  doc.text(report.targetFile || 'N/A', 48, y + 8);
  doc.text((report.type || 'N/A').toUpperCase(), 48, y + 17);
  doc.text(report.status || 'Ready', 48, y + 26);

  doc.text(report.analyst || 'Lead Analyst', 145, y + 8);
  doc.text('AUTHENTIQ AI Multi-Engine v1.0', 145, y + 17);

  doc.setFont('courier', 'normal');
  doc.setFontSize(8);
  doc.setTextColor(100, 116, 139);
  doc.text(report.fileHash || 'Unavailable', 52, y + 33);

  // Forensic Artifacts / Findings Section (Actual Backend Artifacts ONLY)
  y += 46;
  doc.setFont('helvetica', 'bold');
  doc.setFontSize(10.5);
  doc.setTextColor(15, 23, 42);
  doc.text('GENUINE FORENSIC ARTIFACTS & SIGNALS', 14, y);

  y += 6;

  if (report.artifacts && report.artifacts.length > 0) {
    report.artifacts.slice(0, 4).forEach((art) => {
      doc.setFillColor(255, 255, 255);
      doc.setDrawColor(226, 232, 240);
      doc.roundedRect(14, y, pageWidth - 28, 16, 2, 2, 'FD');

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(9);
      doc.setTextColor(15, 23, 42);
      doc.text(art.name, 18, y + 6);

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(8);
      doc.setTextColor(100, 116, 139);
      const descSnippet = art.description.length > 85 ? art.description.substring(0, 82) + '...' : art.description;
      doc.text(descSnippet, 18, y + 11);

      doc.setFont('helvetica', 'bold');
      doc.setFontSize(9);
      doc.setTextColor(ArtScoreColor(art.anomalyScore));
      doc.text(`Anomaly: ${art.anomalyScore}%`, pageWidth - 42, y + 9);

      y += 19;
    });
  } else if (report.indicators && report.indicators.length > 0) {
    report.indicators.slice(0, 4).forEach((ind) => {
      doc.setFillColor(255, 255, 255);
      doc.setDrawColor(226, 232, 240);
      doc.roundedRect(14, y, pageWidth - 28, 12, 2, 2, 'FD');

      doc.setFont('helvetica', 'normal');
      doc.setFontSize(8.5);
      doc.setTextColor(15, 23, 42);
      const indSnippet = ind.length > 100 ? ind.substring(0, 97) + '...' : ind;
      doc.text(`• ${indSnippet}`, 18, y + 8);

      y += 15;
    });
  } else if (report.summary) {
    doc.setFillColor(255, 255, 255);
    doc.setDrawColor(226, 232, 240);
    doc.roundedRect(14, y, pageWidth - 28, 20, 2, 2, 'FD');

    doc.setFont('helvetica', 'normal');
    doc.setFontSize(8.5);
    doc.setTextColor(71, 85, 105);
    const splitSummary = doc.splitTextToSize(report.summary, pageWidth - 36);
    doc.text(splitSummary.slice(0, 3), 18, y + 7);
    y += 24;
  } else {
    doc.setFillColor(255, 255, 255);
    doc.setDrawColor(226, 232, 240);
    doc.roundedRect(14, y, pageWidth - 28, 14, 2, 2, 'FD');

    doc.setFont('helvetica', 'italic');
    doc.setFontSize(8.5);
    doc.setTextColor(148, 163, 184);
    doc.text('No discrete anomaly sub-indicators recorded for this baseline record.', 18, y + 9);
    y += 18;
  }

  // Footer Traceability
  doc.setFont('helvetica', 'italic');
  doc.setFontSize(7.5);
  doc.setTextColor(148, 163, 184);
  doc.text('This certificate represents an automated multi-engine forensic evaluation generated by AUTHENTIQ AI.', 14, 282);
  doc.text(`Page 1 of 1   |   Evidence Trace ID: ${report.id}`, pageWidth - 90, 282);

  doc.save(filename);
}

function ArtScoreColor(score: number): string {
  if (score >= 70) return '#DC2626';
  if (score >= 40) return '#D97706';
  return '#16A34A';
}
