import React from 'react';
import { AlertCircle, Inbox, Loader2 } from 'lucide-react';

export const LoadingState = ({ label = 'Loading data...' }) => (
    <div className="state-block" role="status" aria-live="polite">
        <Loader2 size={28} className="animate-spin" style={{ marginBottom: '0.75rem', color: 'var(--accent-purple)' }} />
        <div>{label}</div>
    </div>
);

export const ErrorState = ({ message, onRetry, retryLabel = 'Try again' }) => (
    <div className="error-block" role="alert">
        <AlertCircle size={16} />
        <span style={{ flex: 1 }}>{message}</span>
        {onRetry && (
            <button className="btn btn-secondary btn-sm" onClick={onRetry}>
                {retryLabel}
            </button>
        )}
    </div>
);

export const EmptyState = ({ title, description, action }) => (
    <div className="state-block">
        <Inbox size={30} style={{ marginBottom: '0.75rem', color: 'var(--text-tertiary)' }} />
        <h3 style={{ fontSize: '1.125rem', marginBottom: '0.375rem' }}>{title}</h3>
        {description && <p className="soft-text" style={{ maxWidth: '640px', margin: '0 auto' }}>{description}</p>}
        {action && <div style={{ marginTop: '1rem' }}>{action}</div>}
    </div>
);
