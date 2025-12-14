import React, { useState, useEffect } from 'react';
import { getTasks } from './lib/api';
import TaskInput from './components/TaskInput';
import TaskList from './components/TaskList';
import ActiveTask from './components/ActiveTask';
import CompletionModal from './components/CompletionModal';

function App() {
  const [tasks, setTasks] = useState([]);
  const [activeTask, setActiveTask] = useState(null);
  const [completedTaskData, setCompletedTaskData] = useState(null); // { task, duration }
  const [isDebugMode, setIsDebugMode] = useState(false);

  // Konami Code Listener
  useEffect(() => {
    const konamiCode = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
    let cursor = 0;

    const onKeyDown = (e) => {
      if (e.key === konamiCode[cursor]) {
        cursor++;
        if (cursor === konamiCode.length) {
          setIsDebugMode(prev => !prev);
          if (!isDebugMode) alert("DEBUG MODE ACTIVATED 🐛"); // Simple alert for now
          else alert("DEBUG MODE DEACTIVATED");
          cursor = 0;
        }
      } else {
        cursor = 0;
      }
    };

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isDebugMode]);

  const refreshTasks = async () => {
    try {
      const res = await getTasks();
      setTasks(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    refreshTasks();
  }, []);

  const handleStartTask = (task) => {
    setActiveTask(task);
  };

  const handleFinishTask = (durationSeconds) => {
    const task = activeTask;
    setActiveTask(null);
    setCompletedTaskData({ task, duration: durationSeconds });
  };

  const handleLogComplete = () => {
    setCompletedTaskData(null);
    refreshTasks();
  };

  const handleDeleteTask = async (id) => {
    // Dynamic import to avoid circular dep or just standard import
    try {
      const { deleteTask } = await import('./lib/api');
      await deleteTask(id);
      refreshTasks();
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="min-h-screen p-8 text-white relative">
      {/* Background blobs */}
      <div className="fixed top-0 left-0 w-96 h-96 bg-primary/20 rounded-full blur-3xl -translate-x-1/2 -translate-y-1/2 pointer-events-none"></div>
      <div className="fixed bottom-0 right-0 w-96 h-96 bg-secondary/20 rounded-full blur-3xl translate-x-1/2 translate-y-1/2 pointer-events-none"></div>

      <div className="max-w-4xl mx-auto relative z-10">
        <header className="mb-12 text-center">
          <h1 className="text-4xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white to-gray-400 mb-2">
            Smart ToDo
          </h1>
          <p className="text-gray-500">
            AI-powered time prediction based on your history
          </p>
        </header>

        <TaskInput onTaskAdded={refreshTasks} />

        <TaskList tasks={tasks} onStart={handleStartTask} onDelete={handleDeleteTask} />
      </div>

      {/* Debug Mode Indicator */}
      {isDebugMode && (
        <div className="fixed top-4 right-4 bg-red-500 text-white px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider animate-pulse z-50">
          Debug Mode
        </div>
      )}

      {activeTask && (
        <ActiveTask task={activeTask} onFinish={handleFinishTask} />
      )}

      {completedTaskData && (
        <CompletionModal
          task={completedTaskData.task}
          durationSeconds={completedTaskData.duration}
          isDebugMode={isDebugMode}
          onClose={() => setCompletedTaskData(null)}
          onLogged={handleLogComplete}
        />
      )}
    </div>
  );
}

export default App;
