import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import '../styles/pages.css';

const Header = () => {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <header className="app-header">
      <Link className="header-brand" to="/predict"><span className="brand-mark">N</span><span>NPA Insight</span></Link>
      <nav className="header-nav" aria-label="Main navigation">
        <Link className={pathname === '/predict' ? 'header-link active' : 'header-link'} to="/predict">Dashboard</Link>
        <Link className={pathname === '/about' ? 'header-about-toggle active' : 'header-about-toggle'} to="/about">About NPA</Link>
      </nav>
      <div className="header-account">
        <span className="account-name">{user?.name || 'Account'}</span>
        <button className="header-logout" type="button" onClick={handleLogout}>Log out</button>
      </div>
    </header>
  );
};

export default Header;
