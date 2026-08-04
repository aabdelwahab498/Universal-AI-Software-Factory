# UI Component Template Specification

Standard layout for React / TypeScript UI components:

```tsx
import React from 'react';

export interface ComponentNameProps {
  id: string;
  title: string;
  onAction?: () => void;
  isLoading?: boolean;
}

export const ComponentName: React.FC<ComponentNameProps> = ({
  id,
  title,
  onAction,
  isLoading = false,
}) => {
  return (
    <div id={id} className="component-container">
      <h3 className="component-title">{title}</h3>
      <button 
        id={`${id}-button`}
        onClick={onAction} 
        disabled={isLoading}
        className="btn-primary"
      >
        {isLoading ? 'Processing...' : 'Execute'}
      </button>
    </div>
  );
};
```
