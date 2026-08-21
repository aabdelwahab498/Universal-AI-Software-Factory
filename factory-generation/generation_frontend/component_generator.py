"""
Component Generator (v0.19.0)
Generates reusable atomic and composite UI components.
"""

from typing import Dict, Any, List, Optional


class ComponentGenerator:
    """
    Generates reusable UI components.
    """

    def generate_button_component(self) -> str:
        """Generates reusable Button component."""
        return """import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary';
}

export const Button: React.FC<ButtonProps> = ({ variant = 'primary', children, ...props }) => (
  <button className={`px-4 py-2 rounded ${variant === 'primary' ? 'bg-blue-600 text-white' : 'bg-gray-200'}`} {...props}>
    {children}
  </button>
);
"""
