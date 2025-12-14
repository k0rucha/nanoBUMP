import React from 'react';
import { Play, CheckCircle, Trash2 } from 'lucide-react';

export default function TaskList({ tasks, onStart, onDelete }) {
    if (tasks.length === 0) {
        return (
            <div className="text-center text-gray-500 mt-12">
                <p>No tasks yet. Start by typing above.</p>
            </div>
        );
    }

    return (
        <div className="space-y-4 max-w-xl mx-auto">
            {tasks.map(task => (
                <div
                    key={task.id}
                    className={`group p-4 rounded-xl flex items-center justify-between border border-gray-800 transition-all hover:border-gray-600 ${task.status === 'done' ? 'bg-gray-900/50 opacity-50' : 'bg-gray-800/50 backdrop-blur-sm'}`}
                >
                    <div>
                        <h3 className={`text-lg font-medium ${task.status === 'done' ? 'line-through text-gray-500' : 'text-white'}`}>
                            {task.title}
                        </h3>
                        <p className="text-sm text-gray-400">
                            Est: {Math.round(task.predicted_time)} mins
                        </p>
                    </div>

                    <div className="flex space-x-2">
                        {task.status !== 'done' && (
                            <button
                                onClick={() => onStart(task)}
                                className="p-3 rounded-full bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500 hover:text-white transition"
                            >
                                <Play size={20} fill="currentColor" />
                            </button>
                        )}
                        {task.status === 'done' && (
                            <CheckCircle size={24} className="text-gray-600" />
                        )}

                        <button
                            onClick={() => onDelete(task.id)}
                            className="p-3 rounded-full text-gray-600 hover:text-red-500 hover:bg-red-500/10 transition opacity-0 group-hover:opacity-100"
                            title="Delete"
                        >
                            <Trash2 size={20} />
                        </button>
                    </div>
                </div>
            ))}
        </div>
    );
}
