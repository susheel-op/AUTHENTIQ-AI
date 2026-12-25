import React, { useState } from 'react';
import { Hero } from '../components/Hero';
import { DashboardStats } from '../components/DashboardStats';
import { AnalysisCardsSection } from '../components/AnalysisCard';
import { MultimodalOverview } from '../components/MultimodalOverview';
import { RecentAnalyses } from '../components/RecentAnalyses';
import { SystemOverview } from '../components/SystemOverview';
import { QuickActions } from '../components/QuickActions';
import { PrivacyBanner } from '../components/PrivacyBanner';
import { HowItWorksModal } from '../components/HowItWorksModal';

export const Dashboard: React.FC = () => {
  const [isHowItWorksOpen, setIsHowItWorksOpen] = useState(false);

  return (
    <div style={{ maxWidth: '1360px', margin: '0 auto' }}>
      {/* 1. Hero Section with Live Forensics Telemetry */}
      <Hero onHowItWorksClick={() => setIsHowItWorksOpen(true)} />

      {/* 2. Key Forensic Detection KPI Metrics (Total Detections, Authentic, AI-Generated, Multimodal Health) */}
      <DashboardStats />

      {/* 3. Start a New Analysis (5 Modality Launchers) */}
      <AnalysisCardsSection />

      {/* 4. Multimodal Forensics Overview & Modality Activity Statistics */}
      <MultimodalOverview />

      {/* 5. Recent Detection History (Left) & Multi-Engine System Overview (Right) */}
      <div
        style={{
          marginTop: '36px',
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1.45fr) minmax(0, 1fr)',
          gap: '24px',
          alignItems: 'stretch',
        }}
        className="dashboard-main-grid"
      >
        <RecentAnalyses />
        <SystemOverview />
      </div>

      {/* 6. Quick Actions */}
      <QuickActions />

      {/* 7. Bottom Privacy Section */}
      <PrivacyBanner />

      {/* 8. How It Works Modal */}
      <HowItWorksModal
        isOpen={isHowItWorksOpen}
        onClose={() => setIsHowItWorksOpen(false)}
      />

      <style>{`
        @media (max-width: 1100px) {
          .dashboard-main-grid {
            grid-template-columns: 1fr !important;
          }
        }
      `}</style>
    </div>
  );
};

export default Dashboard;
