import React, { useState, useEffect } from 'react';
import { predictTask, createTask } from '../lib/api';
import { Sparkles, Plus } from 'lucide-react';

export default function TaskInput({ onTaskAdded }) {
    const [title, setTitle] = useState('');
    const [prediction, setPrediction] = useState(null);
    const [explanation, setExplanation] = useState([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        const timer = setTimeout(() => {
            if (title.length > 1) {
                predictTask(title).then(res => {
                    setPrediction(res.data.minutes);
                    setExplanation(res.data.explanation || []);
                });
            } else {
                setPrediction(null);
                setExplanation([]);
            }
        }, 500);

        return () => clearTimeout(timer);
    }, [title]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!title) return;
        setLoading(true);
        try {
            await createTask(title);
            setTitle('');
            setPrediction(null);
            setExplanation([]);
            onTaskAdded();
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="w-full max-w-xl mx-auto mb-8">
            <form onSubmit={handleSubmit} className="relative group">
                <div className="absolute -inset-0.5 bg-gradient-to-r from-primary to-secondary rounded-lg blur opacity-75 group-hover:opacity-100 transition duration-1000 group-hover:duration-200 animate-tilt"></div>
                <div className="relative flex items-center bg-dark-lighter rounded-lg p-4 leading-none">
                    <input
                        type="text"
                        className="flex-1 bg-transparent outline-none text-white text-lg placeholder-gray-500"
                        placeholder="Add a new task..."
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                    />
                    <button
                        type="submit"
                        disabled={loading}
                        className="ml-4 p-2 bg-indigo-600 rounded-lg hover:bg-indigo-500 transition disabled:opacity-50"
                    >
                        <Plus size={24} />
                    </button>
                </div>
            </form>

            {prediction && (
                <div className="mt-2">
                    <div className="flex items-center text-sm text-gray-400">
                        <Sparkles size={16} className="mr-2 text-yellow-500" />
                        <span>Estimated time: <span className="text-white font-bold">{Math.round(prediction)} mins</span></span>
                    </div>
                    {explanation.length > 0 && (
                        <div className="flex flex-wrap gap-2 mt-2">
                            {explanation.slice(0, 3).map((item, idx) => (
                                <span
                                    key={idx}
                                    className={`text-xs px-2 py-1 rounded-full ${item.coefficient > 0 ? 'bg-red-500/20 text-red-300' : 'bg-green-500/20 text-green-300'}`}
                                >
                                    {item.word} {item.coefficient > 0 ? '+' : ''}{Math.round(item.coefficient * 10) / 10}
                                </span>
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}
