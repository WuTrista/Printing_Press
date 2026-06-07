import axios from 'axios';

const BASE_URL = 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 120000,
  headers: { 'Content-Type': 'application/json' },
});

export const projectsApi = {
  create: (data: { theme: string; description?: string }) =>
    api.post('/projects/', data).then(r => r.data),

  list: (params?: { status?: string; limit?: number; offset?: number }) =>
    api.get('/projects/', { params }).then(r => r.data),

  get: (id: string) =>
    api.get(`/projects/${id}`).then(r => r.data),

  delete: (id: string) =>
    api.delete(`/projects/${id}`),
};

export const workflowApi = {
  start: (projectId: string) =>
    api.post(`/projects/${projectId}/workflow/start`).then(r => r.data),

  status: (projectId: string) =>
    api.get(`/projects/${projectId}/workflow/status`).then(r => r.data),

  confirm: (projectId: string, data: { decision: string; modifications?: string; edited_content?: string }) =>
    api.post(`/projects/${projectId}/workflow/confirm`, data).then(r => r.data),
};

export const storiesApi = {
  getLatest: (projectId: string) =>
    api.get(`/projects/${projectId}/stories/latest`).then(r => r.data),

  get: (projectId: string, storyId: string) =>
    api.get(`/projects/${projectId}/stories/${storyId}`).then(r => r.data),

  list: (projectId: string) =>
    api.get(`/projects/${projectId}/stories/`).then(r => r.data),
};

export const storyboardsApi = {
  getLatest: (projectId: string) =>
    api.get(`/projects/${projectId}/storyboards/latest`).then(r => r.data),

  get: (projectId: string, sbId: string) =>
    api.get(`/projects/${projectId}/storyboards/${sbId}`).then(r => r.data),

  list: (projectId: string) =>
    api.get(`/projects/${projectId}/storyboards/`).then(r => r.data),
};

export const reviewsApi = {
  list: (projectId: string) =>
    api.get(`/projects/${projectId}/reviews/`).then(r => r.data),

  get: (projectId: string, reviewId: string) =>
    api.get(`/projects/${projectId}/reviews/${reviewId}`).then(r => r.data),
};
