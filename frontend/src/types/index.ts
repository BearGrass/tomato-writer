// 项目相关类型
export interface Project {
  id: number;
  title: string;
  genre?: string;
  premise?: string;
  target_word_count?: number;
  created_at: string;
  updated_at?: string;
  characters?: Character[];
  chapters?: Chapter[];
  foreshadowings?: Foreshadowing[];
}

export interface ProjectCreate {
  title: string;
  genre?: string;
  premise?: string;
  target_word_count?: number;
}

export interface ProjectUpdate {
  title?: string;
  genre?: string;
  premise?: string;
  target_word_count?: number;
}

// 章节相关类型
export type ChapterStatus = 'outline' | 'draft' | 'revised' | 'final';

export interface Chapter {
  id: number;
  project_id: number;
  chapter_number: number;
  title?: string;
  outline?: string;
  content?: string;
  status: ChapterStatus;
  metrics?: ChapterMetrics;
  created_at: string;
  updated_at?: string;
}

export interface ChapterCreate {
  project_id: number;
  chapter_number: number;
  title?: string;
  outline?: string;
}

export interface ChapterUpdate {
  chapter_number?: number;
  title?: string;
  outline?: string;
  content?: string;
  status?: ChapterStatus;
  metrics?: ChapterMetrics;
}

export interface ChapterMetrics {
  word_count?: number;
  shuang_score?: number;
  pacing_score?: number;
  hook_score?: number;
}

// 角色相关类型
export type CharacterRole = 'protagonist' | 'supporting' | 'antagonist';

export interface Character {
  id: number;
  project_id: number;
  name: string;
  role: CharacterRole;
  personality?: string;
  background?: string;
  speech_style?: string;
  current_status?: Record<string, unknown>;
  created_at: string;
  updated_at?: string;
}

export interface CharacterCreate {
  project_id: number;
  name: string;
  role?: CharacterRole;
  personality?: string;
  background?: string;
  speech_style?: string;
}

export interface CharacterUpdate {
  name?: string;
  role?: CharacterRole;
  personality?: string;
  background?: string;
  speech_style?: string;
  current_status?: Record<string, unknown>;
}

// 伏笔相关类型
export type ForeshadowingStatus = 'planted' | 'recalled' | 'abandoned';

export interface Foreshadowing {
  id: number;
  project_id: number;
  description: string;
  planted_at?: number;
  recalled_at?: number;
  status: ForeshadowingStatus;
  created_at: string;
  updated_at?: string;
}

// AI 相关类型
export interface ContinueRequest {
  context: string;
  characters?: string;
  instruction?: string;
  stream?: boolean;
}

export interface RewriteRequest {
  original: string;
  instruction: string;
  stream?: boolean;
}

export type CheckType = 'shuang' | 'pacing' | 'hook' | 'ai_tone' | 'comprehensive';

export interface CheckRequest {
  text: string;
  check_type: CheckType;
}

export interface ShuangCheckResult {
  score: number;
  summary: string;
  shuang_points: ShuangPoint[];
  issues: Issue[];
  density: {
    total_words: number;
    shuang_count: number;
    density_score: string;
    average_interval: string;
  };
  recommendations: string[];
}

export interface ShuangPoint {
  type: string;
  position: string;
  content_quote: string;
  intensity: string;
  buildup: { evaluation: string; details: string };
  release: { evaluation: string; details: string };
  suggestion: string;
}

export interface Issue {
  type: string;
  position?: string;
  description: string;
  suggestion: string;
  severity?: string;
}

export interface PacingCheckResult {
  score: number;
  summary: string;
  overall_pacing: string;
  slow_parts: SlowPart[];
  recommendations: { priority: string; suggestion: string }[];
}

export interface SlowPart {
  position: string;
  start_text: string;
  reason: string;
  detail: string;
  suggestion: string;
  severity: string;
  rewrite_example: string;
}

// AI 消息类型
export interface AIMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

// 健康度仪表盘
export interface HealthDashboard {
  shuang_score: number;
  pacing_score: number;
  hook_score: number;
  total_score: number;
}