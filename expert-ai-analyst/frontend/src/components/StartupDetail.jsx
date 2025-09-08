import React from 'react';

// A robust, recursive renderer for nested data from the AI
const renderValue = (value, level = 0) => {
    if (value === null || typeof value === 'undefined') {
        return <span style={{ color: '#888' }}>N/A</span>;
    }

    if (Array.isArray(value)) {
        return (
            <ul style={{ margin: 0, paddingLeft: '20px' }}>
                {value.map((item, index) => (
                    <li key={index}>{renderValue(item, level + 1)}</li>
                ))}
            </ul>
        );
    }

    if (typeof value === 'object') {
        return (
            <ul style={{ margin: 0, paddingLeft: '20px' }}>
                {Object.entries(value).map(([key, val]) => (
                    <li key={key}>
                        <strong style={{ textTransform: 'capitalize' }}>{key.replace(/_/g, ' ')}:</strong> {renderValue(val, level + 1)}
                    </li>
                ))}
            </ul>
        );
    }

    return String(value);
};

const DetailRow = ({ label, value }) => (
    <div className="detail-row">
        <h4>{label}</h4>
        <div>{renderValue(value)}</div>
    </div>
);

const StartupDetail = ({ startup }) => {
    if (!startup) {
        return <div className="detail-section-placeholder">Select a startup to see the details.</div>;
    }

    const analysis = startup.analysis || {};

    return (
        <div className="detail-section">
            <h2>Analysis for: {startup.filename}</h2>
            <div className="detail-card">
                <h3>{analysis.startup_name || 'Name Not Available'}</h3>
                
                <DetailRow label="Summary" value={analysis.summary} />
                <DetailRow label="Founders" value={analysis.founders} />
                <DetailRow label="Problem Statement" value={analysis.problem_statement} />
                <DetailRow label="Solution" value={analysis.solution} />
                <DetailRow label="Funding" value={analysis.funding} />
                <DetailRow label="Market" value={analysis.market} />
                <DetailRow label="Risks" value={analysis.risks} />
                <DetailRow label="Key Insights" value={analysis.key_insights} />

            </div>
        </div>
    );
};

export default StartupDetail;
