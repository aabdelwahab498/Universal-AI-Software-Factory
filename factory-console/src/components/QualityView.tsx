// factory-console/src/components/QualityView.tsx
import React from 'react';

export const QualityView: React.FC = () => {
  const qualityScorecard = {
    overall_score: 92.5,
    code_quality: 95.0,
    architecture: 90.0,
    security: 92.0,
    testing: 90.0,
    maintainability: 88.0,
    documentation: 95.0
  };

  return (
    <div style={{ padding: '24px' }}>
      <h2>Retrospective Quality Scorecards</h2>
      <div style={{ backgroundColor: '#1e293b', padding: '24px', borderRadius: '8px', marginBottom: '24px' }}>
        <h3 style={{ margin: '0 0 16px 0' }}>Overall Project Quality Score: <span style={{ color: '#10b981' }}>{qualityScorecard.overall_score}%</span></h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
          <div><strong>Code Quality:</strong> {qualityScorecard.code_quality}%</div>
          <div><strong>Architecture:</strong> {qualityScorecard.architecture}%</div>
          <div><strong>Security:</strong> {qualityScorecard.security}%</div>
          <div><strong>Testing:</strong> {qualityScorecard.testing}%</div>
          <div><strong>Maintainability:</strong> {qualityScorecard.maintainability}%</div>
          <div><strong>Documentation:</strong> {qualityScorecard.documentation}%</div>
        </div>
      </div>
    </div>
  );
};
