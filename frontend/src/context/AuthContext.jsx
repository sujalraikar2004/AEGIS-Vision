import { createContext, useContext } from 'react';

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  // Default user - no authentication required
  const user = {
    full_name: 'Inspector Vijay Khanna',
    email: 'vijay.khanna@police.gov.in',
    role: 'Inspector',
    badge_number: 'IPS-2024-001'
  };

  const value = {
    user,
    loading: false,
    isAuthenticated: true
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
