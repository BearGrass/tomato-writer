export interface Project {
  id: number
  name: string
  description: string | null
  created_at: string
  updated_at: string | null
}

export interface CreateProjectRequest {
  name: string
  description?: string
}

const API_BASE = '/api/projects'

export async function getProjects(): Promise<Project[]> {
  const response = await fetch(API_BASE)
  if (!response.ok) {
    throw new Error('Failed to fetch projects')
  }
  return response.json()
}

export async function getProject(id: number): Promise<Project> {
  const response = await fetch(`${API_BASE}/${id}`)
  if (!response.ok) {
    throw new Error('Failed to fetch project')
  }
  return response.json()
}

export async function createProject(data: CreateProjectRequest): Promise<Project> {
  const response = await fetch(API_BASE, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    throw new Error('Failed to create project')
  }
  return response.json()
}

export async function updateProject(id: number, data: Partial<CreateProjectRequest>): Promise<Project> {
  const response = await fetch(`${API_BASE}/${id}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })
  if (!response.ok) {
    throw new Error('Failed to update project')
  }
  return response.json()
}

export async function deleteProject(id: number): Promise<void> {
  const response = await fetch(`${API_BASE}/${id}`, {
    method: 'DELETE',
  })
  if (!response.ok) {
    throw new Error('Failed to delete project')
  }
}