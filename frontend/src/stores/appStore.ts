import { create } from 'zustand';
import { Project, Chapter, AIMessage, HealthDashboard } from '../types';

interface AppState {
  // 当前项目
  currentProject: Project | null;
  setCurrentProject: (project: Project | null) => void;

  // 当前编辑的章节
  currentChapter: Chapter | null;
  setCurrentChapter: (chapter: Chapter | null) => void;

  // 侧边栏状态
  leftSidebarOpen: boolean;
  rightSidebarOpen: boolean;
  toggleLeftSidebar: () => void;
  toggleRightSidebar: () => void;

  // AI 面板
  aiMessages: AIMessage[];
  addAIMessage: (message: Omit<AMessage, 'id' | 'timestamp'>) => void;
  clearAIMessages: () => void;

  // 健康度仪表盘
  healthDashboard: HealthDashboard | null;
  setHealthDashboard: (dashboard: HealthDashboard | null) => void;

  // 编辑器状态
  editorContent: string;
  setEditorContent: (content: string) => void;
  selectedText: string;
  setSelectedText: (text: string) => void;

  // 项目树选中的 tab
  projectTreeTab: 'chapters' | 'characters' | 'foreshadowings';
  setProjectTreeTab: (tab: 'chapters' | 'characters' | 'foreshadowings') => void;
}

export const useAppStore = create<AppState>((set) => ({
  // 当前项目
  currentProject: null,
  setCurrentProject: (project) => set({ currentProject: project }),

  // 当前编辑的章节
  currentChapter: null,
  setCurrentChapter: (chapter) => set({ currentChapter: chapter }),

  // 侧边栏状态
  leftSidebarOpen: true,
  rightSidebarOpen: true,
  toggleLeftSidebar: () => set((state) => ({ leftSidebarOpen: !state.leftSidebarOpen })),
  toggleRightSidebar: () => set((state) => ({ rightSidebarOpen: !state.rightSidebarOpen })),

  // AI 面板
  aiMessages: [],
  addAIMessage: (message) => set((state) => ({
    aiMessages: [
      ...state.aiMessages,
      {
        ...message,
        id: `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        timestamp: new Date(),
      },
    ],
  })),
  clearAIMessages: () => set({ aiMessages: [] }),

  // 健康度仪表盘
  healthDashboard: null,
  setHealthDashboard: (dashboard) => set({ healthDashboard: dashboard }),

  // 编辑器状态
  editorContent: '',
  setEditorContent: (content) => set({ editorContent: content }),
  selectedText: '',
  setSelectedText: (text) => set({ selectedText: text }),

  // 项目树 tab
  projectTreeTab: 'chapters',
  setProjectTreeTab: (tab) => set({ projectTreeTab: tab }),
}));

// 修复类型
interface AMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}