import React from 'react';
import { useAuth } from '../contexts/AuthContext';

const Header = () => {
  const { user } = useAuth();
  const toggleAbout = () => {
    // Implement toggle logic here
  };
  return (
    <header className="app-header">
      <div className="logo">NPA Prediction</div>
      <button onClick={toggleAbout} className="toggle-about">About</button>
      {user &&
        <span className="user">
          <a href="/auth">Logout</a>
        </span>
      }
    </header>
  );
};
export default Header;