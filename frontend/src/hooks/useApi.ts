import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Project, ProjectCreate, ProjectUpdate, Chapter, ChapterCreate, ChapterUpdate, Character, CharacterCreate, CharacterUpdate, CheckRequest, ContinueRequest, RewriteRequest } from '../types';

const API_BASE = '/api';

// ============== Projects API ==============

export const useProjects = () => {
  return useQuery({
    queryKey: ['projects'],
    queryFn: async (): Promise<Project[]> => {
      const res = await fetch(`${API_BASE}/projects/`);
      if (!res.ok) throw new Error('Failed to fetch projects');
      return res.json();
    },
  });
};

export const useProject = (id: number | null) => {
  return useQuery({
    queryKey: ['project', id],
    queryFn: async (): Promise<Project> => {
      const res = await fetch(`${API_BASE}/projects/${id}`);
      if (!res.ok) throw new Error('Failed to fetch project');
      return res.json();
    },
    enabled: id !== null,
  });
};

export const useCreateProject = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: ProjectCreate): Promise<Project> => {
      const res = await fetch(`${API_BASE}/projects/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to create project');
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });
};

export const useUpdateProject = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, data }: { id: number; data: ProjectUpdate }): Promise<Project> => {
      const res = await fetch(`${API_BASE}/projects/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to update project');
      return res.json();
    },
    onSuccess: (_, { id }) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
      queryClient.invalidateQueries({ queryKey: ['project', id] });
    },
  });
};

export const useDeleteProject = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (id: number): Promise<void> => {
      const res = await fetch(`${API_BASE}/projects/${id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error('Failed to delete project');
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] });
    },
  });
};

// ============== Chapters API ==============

export const useChapters = (projectId: number | null) => {
  return useQuery({
    queryKey: ['chapters', projectId],
    queryFn: async (): Promise<Chapter[]> => {
      const res = await fetch(`${API_BASE}/chapters/project/${projectId}`);
      if (!res.ok) throw new Error('Failed to fetch chapters');
      return res.json();
    },
    enabled: projectId !== null,
  });
};

export const useChapter = (id: number | null) => {
  return useQuery({
    queryKey: ['chapter', id],
    queryFn: async (): Promise<Chapter> => {
      const res = await fetch(`${API_BASE}/chapters/${id}`);
      if (!res.ok) throw new Error('Failed to fetch chapter');
      return res.json();
    },
    enabled: id !== null,
  });
};

export const useCreateChapter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: ChapterCreate): Promise<Chapter> => {
      const res = await fetch(`${API_BASE}/chapters/project/${data.project_id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to create chapter');
      return res.json();
    },
    onSuccess: (_, data) => {
      queryClient.invalidateQueries({ queryKey: ['chapters', data.project_id] });
    },
  });
};

export const useUpdateChapter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, data }: { id: number; data: ChapterUpdate; projectId: number }): Promise<Chapter> => {
      const res = await fetch(`${API_BASE}/chapters/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to update chapter');
      return res.json();
    },
    onSuccess: (_, { id, projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['chapter', id] });
      queryClient.invalidateQueries({ queryKey: ['chapters', projectId] });
    },
  });
};

export const useDeleteChapter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id }: { id: number; projectId: number }): Promise<void> => {
      const res = await fetch(`${API_BASE}/chapters/${id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error('Failed to delete chapter');
    },
    onSuccess: (_, { projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['chapters', projectId] });
    },
  });
};

export const useGenerateChapter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ chapterId, includeCharacters }: { chapterId: number; includeCharacters?: boolean }): Promise<{ content: string }> => {
      const res = await fetch(`${API_BASE}/chapters/${chapterId}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ include_characters: includeCharacters }),
      });
      if (!res.ok) throw new Error('Failed to generate chapter');
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chapter'] });
    },
  });
};

// ============== Characters API ==============

export const useCharacters = (projectId: number | null) => {
  return useQuery({
    queryKey: ['characters', projectId],
    queryFn: async (): Promise<Character[]> => {
      const res = await fetch(`${API_BASE}/characters/project/${projectId}`);
      if (!res.ok) throw new Error('Failed to fetch characters');
      return res.json();
    },
    enabled: projectId !== null,
  });
};

export const useCreateCharacter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ projectId, data }: { projectId: number; data: CharacterCreate }): Promise<Character> => {
      const res = await fetch(`${API_BASE}/characters/project/${projectId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to create character');
      return res.json();
    },
    onSuccess: (_, { projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['characters', projectId] });
    },
  });
};

export const useUpdateCharacter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id, data }: { id: number; data: CharacterUpdate; projectId: number }): Promise<Character> => {
      const res = await fetch(`${API_BASE}/characters/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      if (!res.ok) throw new Error('Failed to update character');
      return res.json();
    },
    onSuccess: (_, { projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['characters', projectId] });
    },
  });
};

export const useDeleteCharacter = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ id }: { id: number; projectId: number }): Promise<void> => {
      const res = await fetch(`${API_BASE}/characters/${id}`, { method: 'DELETE' });
      if (!res.ok) throw new Error('Failed to delete character');
    },
    onSuccess: (_, { projectId }) => {
      queryClient.invalidateQueries({ queryKey: ['characters', projectId] });
    },
  });
};

// ============== AI API ==============

export const useAIContinue = () => {
  return useMutation({
    mutationFn: async (request: ContinueRequest): Promise<string> => {
      const res = await fetch(`${API_BASE}/ai/continue`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...request, stream: false }),
      });
      if (!res.ok) throw new Error('Failed to continue writing');
      const data = await res.json();
      return data.content;
    },
  });
};

export const useAIRewrite = () => {
  return useMutation({
    mutationFn: async (request: RewriteRequest): Promise<string> => {
      const res = await fetch(`${API_BASE}/ai/rewrite`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...request, stream: false }),
      });
      if (!res.ok) throw new Error('Failed to rewrite');
      const data = await res.json();
      return data.content;
    },
  });
};

export const useAICheck = () => {
  return useMutation({
    mutationFn: async (request: CheckRequest): Promise<Record<string, unknown>> => {
      const res = await fetch(`${API_BASE}/ai/check`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request),
      });
      if (!res.ok) throw new Error('Failed to check');
      return res.json();
    },
  });
};

// SSE 流式请求
export const streamAIContinue = async (
  request: ContinueRequest,
  onChunk: (text: string) => void,
  onDone: () => void
) => {
  const res = await fetch(`${API_BASE}/ai/continue`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...request, stream: true }),
  });

  if (!res.ok) throw new Error('Failed to stream');

  const reader = res.body?.getReader();
  if (!reader) return;

  const decoder = new TextDecoder();

  while (true) {
    const { done, value } = await reader.read();
    if (done) {
      onDone();
      break;
    }

    const text = decoder.decode(value);
    const lines = text.split('\n');

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = line.slice(6);
        if (data === '[DONE]') {
          onDone();
          return;
        }
        try {
          const parsed = JSON.parse(data);
          if (parsed.content) {
            onChunk(parsed.content);
          }
        } catch {
          // ignore parse errors
        }
      }
    }
  }
};