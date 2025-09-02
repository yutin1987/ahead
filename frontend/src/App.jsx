import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import UploadPage from './UploadPage';
import UsersPage from './UsersPage';

function App() {
  return (
    <Router>
      <div className="min-h-screen">
        <nav className="bg-blue-600 text-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center h-16">
              <h1 className="text-2xl font-bold tracking-wide">AHEAD</h1>
              <div className="hidden md:flex space-x-8">
                <Link 
                  to="/" 
                  className="text-white hover:bg-blue-700 px-4 py-2 rounded-md text-sm font-medium transition-colors duration-200 hover:scale-105 transform"
                >
                  首頁
                </Link>
                <Link 
                  to="/users" 
                  className="text-white hover:bg-blue-700 px-4 py-2 rounded-md text-sm font-medium transition-colors duration-200 hover:scale-105 transform"
                >
                  用戶
                </Link>
              </div>
              
              {/* Mobile menu button - for future mobile responsiveness */}
              <div className="md:hidden">
                <button className="text-white hover:bg-blue-700 p-2 rounded-md">
                  <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </nav>

        <main className="min-h-[calc(100vh-4rem)]">
          <Routes>
            <Route path="/" element={<UploadPage />} />
            <Route path="/users" element={<UsersPage />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
