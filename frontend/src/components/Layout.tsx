import { ReactNode } from 'react';
import { useAppStore } from '../stores/appStore';
import { Menu, X, Sparkles } from 'lucide-react';

interface LayoutProps {
  leftPanel: ReactNode;
  mainContent: ReactNode;
  rightPanel: ReactNode;
}

export default function Layout({ leftPanel, mainContent, rightPanel }: LayoutProps) {
  const {
    leftSidebarOpen,
    rightSidebarOpen,
    toggleLeftSidebar,
    toggleRightSidebar,
    currentProject,
  } = useAppStore();

  return (
    <div className="h-screen bg-gray-900 text-gray-100 flex flex-col">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 px-4 py-2 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-4">
          <button
            onClick={toggleLeftSidebar}
            className="p-1.5 hover:bg-gray-700 rounded transition-colors"
            title={leftSidebarOpen ? '隐藏项目面板' : '显示项目面板'}
          >
            {leftSidebarOpen ? <X size={18} /> : <Menu size={18} />}
          </button>
          <div className="flex items-center gap-2">
            <span className="text-xl">🍅</span>
            <span className="font-bold text-lg">番茄写作</span>
          </div>
          {currentProject && (
            <span className="text-gray-400 text-sm">
              {currentProject.title} · {currentProject.target_word_count ? `${currentProject.target_word_count / 10000}万字` : ''}
            </span>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button className="px-3 py-1 bg-gray-700 rounded text-sm hover:bg-gray-600 transition-colors">
            导出
          </button>
          <button className="px-3 py-1 bg-orange-600 rounded text-sm hover:bg-orange-500 transition-colors">
            发布
          </button>
          <button
            onClick={toggleRightSidebar}
            className="p-1.5 hover:bg-gray-700 rounded transition-colors flex items-center gap-1"
            title={rightSidebarOpen ? '隐藏 AI 面板' : '显示 AI 面板'}
          >
            <Sparkles size={18} className="text-orange-400" />
          </button>
        </div>
      </header>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left sidebar */}
        <aside
          className={`
            ${leftSidebarOpen ? 'w-56' : 'w-0'}
            transition-all duration-300 ease-in-out
            bg-gray-800 border-r border-gray-700
            overflow-hidden shrink-0
          `}
        >
          <div className="w-56 h-full overflow-y-auto">
            {leftPanel}
          </div>
        </aside>

        {/* Main editor area */}
        <main className="flex-1 overflow-hidden bg-gray-900">
          {mainContent}
        </main>

        {/* Right sidebar */}
        <aside
          className={`
            ${rightSidebarOpen ? 'w-72' : 'w-0'}
            transition-all duration-300 ease-in-out
            bg-gray-800 border-l border-gray-700
            overflow-hidden shrink-0
          `}
        >
          <div className="w-72 h-full overflow-y-auto">
            {rightPanel}
          </div>
        </aside>
      </div>
    </div>
  );
}