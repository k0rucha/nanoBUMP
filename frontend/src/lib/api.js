import axios from 'axios';

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000',
});

export const getTasks = () => api.get('/tasks');
export const createTask = (title) => api.post('/tasks', { title });
export const deleteTask = (id) => api.delete(`/tasks/${id}`);
export const predictTask = (title) => api.post('/predict', { title });
export const logTask = (data) => api.post('/log', data);

export default api;
