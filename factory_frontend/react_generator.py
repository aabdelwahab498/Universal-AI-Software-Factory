"""
React Code Generator (v1.0.0)
Generates complete React + TypeScript web applications: Pages, Layouts, Components, Custom Hooks,
API Layer (Axios with interceptors), AuthContext, Protected Routes, Forms, Validation, State Management, and React Router v6.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile
from mobile_factory.code_generation.domain_generator import DomainCodeGenerator


class ReactCodeGenerator:
    """
    Generates production-ready React + TypeScript web application codebases.
    Implements Workstream 4: React Generation.
    """

    def __init__(self, domain_gen: Optional[DomainCodeGenerator] = None) -> None:
        self.domain_gen = domain_gen or DomainCodeGenerator()

    def generate_react_project(
        self,
        project_name: str,
        entities: List[DomainEntity],
        auth_enabled: bool = True
    ) -> List[GeneratedFile]:
        """
        Generates full React + TypeScript application files.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []

        # 1. Package & Vite / TS Config
        files.append(self._generate_package_json(project_name))
        files.append(self._generate_tsconfig())
        files.append(self._generate_index_html(project_name))
        files.append(self._generate_main_tsx())
        files.append(self._generate_app_tsx(entities, auth_enabled))

        # 2. Infrastructure (API Client, Auth, Routing, Layouts)
        files.append(self._generate_api_client())
        files.append(self._generate_auth_context(auth_enabled))
        files.append(self._generate_protected_route())
        files.append(self._generate_layouts())

        # 3. Custom Hooks & UI Components
        files.append(self._generate_hooks())
        files.append(self._generate_components())

        # 4. Entity pages & API services
        for entity in entities:
            # Domain Interfaces
            files.extend(self.domain_gen.generate_domain_layer(entity, language="typescript"))
            # API Service Layer
            files.append(self._generate_entity_api_service(entity))
            # Pages
            files.append(self._generate_entity_list_page(entity))

        return files

    def _generate_package_json(self, project_name: str) -> GeneratedFile:
        content = f"""{{
  "name": "{project_name.lower()}-web",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {{
    "dev": "vite",
    "build": "tsc && vite build",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0",
    "preview": "vite preview"
  }},
  "dependencies": {{
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.2",
    "lucide-react": "^0.294.0"
  }},
  "devDependencies": {{
    "@types/react": "^18.2.37",
    "@types/react-dom": "^18.2.15",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.2.2",
    "vite": "^5.0.0"
  }}
}}
"""
        return GeneratedFile(
            path="package.json",
            content=content.strip(),
            file_type="CONFIG",
            platform="REACT"
        )

    def _generate_tsconfig(self) -> GeneratedFile:
        content = """{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noImplicitReturns": true
  },
  "include": ["src"]
}
"""
        return GeneratedFile(
            path="tsconfig.json",
            content=content.strip(),
            file_type="CONFIG",
            platform="REACT"
        )

    def _generate_index_html(self, project_name: str) -> GeneratedFile:
        content = f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{project_name}</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
"""
        return GeneratedFile(
            path="index.html",
            content=content.strip(),
            file_type="CONFIG",
            platform="REACT"
        )

    def _generate_main_tsx(self) -> GeneratedFile:
        content = """import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.tsx';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
"""
        return GeneratedFile(
            path="src/main.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_app_tsx(self, entities: List[DomainEntity], auth_enabled: bool) -> GeneratedFile:
        routes = []
        for e in entities:
            name = e.entity_name
            routes.append(f"            <Route path=\"/{name.lower()}s\" element={{{name}ListPage /}} />")

        routes_str = "\n".join(routes)
        auth_wrap_start = "<AuthProvider>" if auth_enabled else "<React.Fragment>"
        auth_wrap_end = "</AuthProvider>" if auth_enabled else "</React.Fragment>"

        content = f"""import React from 'react';
import {{ BrowserRouter as Router, Routes, Route, Navigate }} from 'react-router-dom';
import {{ AuthProvider }} from './context/AuthContext';
import {{ MainLayout }} from './layouts/MainLayout';
import {{ ProtectedRoute }} from './components/ProtectedRoute';
import {{ LoginPage }} from './pages/LoginPage';

export const App: React.FC = () => {{
  return (
    {auth_wrap_start}
      <Router>
        <Routes>
          <Route path="/login" element={{<LoginPage />}} />
          <Route path="/" element={{<ProtectedRoute><MainLayout /></ProtectedRoute>}}>
{routes_str}
            <Route path="*" element={{<Navigate to="/" replace />}} />
          </Route>
        </Routes>
      </Router>
    {auth_wrap_end}
  );
}};

export default App;
"""
        return GeneratedFile(
            path="src/App.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_api_client(self) -> GeneratedFile:
        content = """import axios from 'axios';

export const apiClient = axios.create({
  baseURL: 'http://localhost:5000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
    }
    return Promise.reject(error);
  }
);
"""
        return GeneratedFile(
            path="src/api/client.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_auth_context(self, auth_enabled: bool) -> GeneratedFile:
        content = """import React, { createContext, useContext, useState, useEffect } from 'react';

interface AuthContextType {
  isAuthenticated: boolean;
  token: string | null;
  login: (token: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(localStorage.getItem('auth_token'));

  const login = (newToken: string) => {
    localStorage.setItem('auth_token', newToken);
    setToken(newToken);
  };

  const logout = () => {
    localStorage.removeItem('auth_token');
    setToken(null);
  };

  return (
    <AuthContext.Provider value={{ isAuthenticated: !!token, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
"""
        return GeneratedFile(
            path="src/context/AuthContext.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_protected_route(self) -> GeneratedFile:
        content = """import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated } = useAuth();
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};
"""
        return GeneratedFile(
            path="src/components/ProtectedRoute.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_layouts(self) -> GeneratedFile:
        content = """import React from 'react';
import { Outlet, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export const MainLayout: React.FC = () => {
  const { logout } = useAuth();

  return (
    <div style={{ display: 'flex', minHeight: '100vh', fontFamily: 'sans-serif' }}>
      <aside style={{ width: '240px', background: '#1e293b', color: '#fff', padding: '1rem' }}>
        <h2>Factory Console</h2>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <Link to="/" style={{ color: '#fff', textDecoration: 'none' }}>Dashboard</Link>
        </nav>
      </aside>
      <main style={{ flex: 1, padding: '2rem', background: '#f8fafc' }}>
        <header style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '2rem' }}>
          <h1>Application Workspace</h1>
          <button onClick={logout} style={{ padding: '0.5rem 1rem', cursor: 'pointer' }}>Logout</button>
        </header>
        <Outlet />
      </main>
    </div>
  );
};
"""
        return GeneratedFile(
            path="src/layouts/MainLayout.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_hooks(self) -> GeneratedFile:
        content = """import { useState, useEffect } from 'react';

export function useFetch<T>(fetchFn: () => Promise<T>) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    fetchFn()
      .then((res) => {
        if (isMounted) setData(res);
      })
      .catch((err) => {
        if (isMounted) setError(err.message || 'Error loading data');
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, []);

  return { data, loading, error };
}
"""
        return GeneratedFile(
            path="src/hooks/useFetch.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_components(self) -> GeneratedFile:
        content = """import React from 'react';

export const Button: React.FC<React.ButtonHTMLAttributes<HTMLButtonElement>> = ({ children, ...props }) => (
  <button
    style={{
      padding: '0.5rem 1rem',
      backgroundColor: '#2563eb',
      color: '#fff',
      border: 'none',
      borderRadius: '0.375rem',
      cursor: 'pointer',
    }}
    {...props}
  >
    {children}
  </button>
);

export const Input: React.FC<React.InputHTMLAttributes<HTMLInputElement>> = (props) => (
  <input
    style={{
      padding: '0.5rem',
      border: '1px solid #cbd5e1',
      borderRadius: '0.375rem',
      width: '100%',
    }}
    {...props}
  />
);
"""
        return GeneratedFile(
            path="src/components/UIComponents.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_entity_api_service(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import {{ apiClient }} from './client';
import {{ {name} }} from '../domain/entities/{name}';

export const {name.lower()}ApiService = {{
  getAll: async (page = 1, pageSize = 10): Promise<{name}[]> => {{
    const response = await apiClient.get('/{name.lower()}s', {{ params: {{ page, pageSize }} }});
    return response.data;
  }},

  getById: async (id: string): Promise<{name}> => {{
    const response = await apiClient.get(`/{name.lower()}s/${{id}}`);
    return response.data;
  }},

  create: async (data: Partial<{name}>): Promise<{name}> => {{
    const response = await apiClient.post('/{name.lower()}s', data);
    return response.data;
  }}
}};
"""
        return GeneratedFile(
            path=f"src/api/{name.lower()}Service.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_entity_list_page(self, entity: DomainEntity) -> GeneratedFile:
        name = entity.entity_name
        content = f"""import React, {{ useEffect, useState }} from 'react';
import {{ {name.lower()}ApiService }} from '../api/{name.lower()}Service';
import {{ {name} }} from '../domain/entities/{name}';

export const {name}ListPage: React.FC = () => {{
  const [items, setItems] = useState<{name}[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {{
    {name.lower()}ApiService.getAll()
      .then(setItems)
      .finally(() => setLoading(false));
  }}, []);

  if (loading) return <div>Loading {name}s...</div>;

  return (
    <div>
      <h2>{name}s Management</h2>
      <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '1rem' }}>
        <thead>
          <tr style={{ background: '#e2e8f0', textAlign: 'left' }}>
            <th style={{ padding: '0.5rem' }}>ID</th>
            <th style={{ padding: '0.5rem' }}>Created At</th>
          </tr>
        </thead>
        <tbody>
          {{items.map((item) => (
            <tr key={{item.id}} style={{ borderBottom: '1px solid #e2e8f0' }}>
              <td style={{ padding: '0.5rem' }}>{{item.id}}</td>
              <td style={{ padding: '0.5rem' }}>{{item.createdAt}}</td>
            </tr>
          ))}}
        </tbody>
      </table>
    </div>
  );
}};
"""
        return GeneratedFile(
            path=f"src/pages/{name}ListPage.tsx",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )
