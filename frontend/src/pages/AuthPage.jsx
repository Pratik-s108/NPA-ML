import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import LoginForm from '../components/LoginForm';
import SignupForm from '../components/SignupForm';
import ForgotPassword from '../components/ForgotPassword';
import AuthTabs from '../components/AuthTabs';

const AuthPage = () => {
  return (
    <div className="auth-container">
      <AuthTabs />

      {activeTab === 'login' && <LoginForm />}
      {activeTab === 'signup' && <SignupForm />}
      <ForgotPassword />
    </div>
  );
};
export default AuthPage;