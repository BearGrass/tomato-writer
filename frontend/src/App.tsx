import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Layout from './components/Layout';
import ProjectTree from './components/ProjectTree';
import Editor from './components/Editor';
import AIPanel from './components/AIPanel';
import { useAppStore } from './stores/appStore';
import { useProjects } from './hooks/useApi';
import { useEffect } from 'react';
import { Plus, FolderOpen, ChevronRight } from 'lucide-react';

const queryClient = new QueryClient();

// 项目选择页面
function ProjectSelect() {
  const { data: projects = [], isLoading } = useProjects();
  const { setCurrentProject } = useAppStore();

  return (
    <div className="h-screen flex items-center justify-center bg-gray-900">
      <div className="text-center max-w-md">
        <div className="text-6xl mb-4">🍅</div>
        <h1 className="text-2xl font-bold text-gray-100 mb-2">番茄写作</h1>
        <p className="text-gray-500 mb-6">AI 驱动的短篇爽文写作助手</p>

        {isLoading ? (
          <div className="text-gray-400">加载中...</div>
        ) : projects.length === 0 ? (
          <div>
            <p className="text-gray-500 mb-4">还没有项目，创建一个开始写作吧</p>
            <button className="px-6 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-500 transition-colors flex items-center gap-2 mx-auto">
              <Plus size={18} />
              创建项目
            </button>
          </div>
        ) : (
          <div className="grid gap-2">
            {projects.map((project) => (
              <button
                key={project.id}
                onClick={() => setCurrentProject(project)}
                className="w-full p-4 bg-gray-800 rounded-lg border border-gray-700 hover:border-orange-500 hover:bg-gray-750 transition-all text-left flex items-center justify-between group"
              >
                <div className="flex items-center gap-3">
                  <FolderOpen size={20} className="text-orange-400" />
                  <div className="text-left">
                    <div className="font-medium text-gray-100">{project.title}</div>
                    {project.genre && (
                      <div className="text-sm text-gray-500">{project.genre}</div>
                    )}
                  </div>
                </div>
                <ChevronRight size={18} className="text-gray-600 group-hover:text-orange-400 transition-colors" />
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// 主编辑界面
function EditorLayout() {
  return (
    <Layout
      leftPanel={<ProjectTree />}
      mainContent={<Editor />}
      rightPanel={<AIPanel />}
    />
  );
}

function AppContent() {
  const { currentProject, setCurrentProject } = useAppStore();
  const { data: projects = [] } = useProjects();

  // 默认选择第一个项目
  useEffect(() => {
    if (projects.length > 0 && !currentProject) {
      setCurrentProject(projects[0]);
    }
  }, [projects, currentProject, setCurrentProject]);

  // 没有选择项目时显示选择页面
  if (!currentProject) {
    return <ProjectSelect />;
  }

  return <EditorLayout />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AppContent />
    </QueryClientProvider>
  );
}