import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Home from './pages/Home';
import SingleChat from './pages/SingleChat';
import ContextChat from './pages/ContextChat';
import BatchCall from './pages/BatchCall';
import Evaluation from './pages/Evaluation';

function App() {
  return (
    <Router>
      <div className="min-h-screen flex flex-col">
        {/* 导航栏 */}
        <nav className="bg-gradient-to-r from-primary-600 to-secondary-600 text-white shadow-lg">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="py-4">
              <h1 className="text-2xl font-semibold mb-4">
                AIE1902 - 大模型API调用与评估系统
              </h1>
              <ul className="flex flex-wrap gap-2">
                <li>
                  <Link 
                    to="/" 
                    className="px-4 py-2 rounded-lg hover:bg-white/20 transition-all duration-200 inline-block"
                  >
                    首页
                  </Link>
                </li>
                <li>
                  <Link 
                    to="/single" 
                    className="px-4 py-2 rounded-lg hover:bg-white/20 transition-all duration-200 inline-block"
                  >
                    单次对话
                  </Link>
                </li>
                <li>
                  <Link 
                    to="/context" 
                    className="px-4 py-2 rounded-lg hover:bg-white/20 transition-all duration-200 inline-block"
                  >
                    上下文对话
                  </Link>
                </li>
                <li>
                  <Link 
                    to="/batch" 
                    className="px-4 py-2 rounded-lg hover:bg-white/20 transition-all duration-200 inline-block"
                  >
                    批量调用
                  </Link>
                </li>
                <li>
                  <Link 
                    to="/evaluation" 
                    className="px-4 py-2 rounded-lg hover:bg-white/20 transition-all duration-200 inline-block"
                  >
                    评估功能
                  </Link>
                </li>
              </ul>
            </div>
          </div>
        </nav>
        
        {/* 主内容区 */}
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/single" element={<SingleChat />} />
            <Route path="/context" element={<ContextChat />} />
            <Route path="/batch" element={<BatchCall />} />
            <Route path="/evaluation" element={<Evaluation />} />
          </Routes>
        </main>
        
        {/* 底部 */}
        <footer className="bg-gray-800 text-white text-center py-6 mt-auto">
          <p>&copy; 2026 AIE1902. 大模型API调用与评估系统</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;
