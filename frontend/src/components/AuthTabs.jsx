import React, { useState } from 'react';

const AuthTabs = () => {
  const [activeTab, setActiveTab] = useState('login');
  const toggleTab = (tab) => setActiveTab(tab);
  return (
    <div className="auth-tabs">
      <button onClick={() => toggleTab('login')}>Login</button>
      <button onClick={() => toggleTab('signup')}>Sign Up</button>
    </div>
  );
};
export default AuthTabs;