import React, { useState, useEffect } from 'react';
import { Square } from 'lucide-react';

export default function ActiveTask({ task, onFinish }) {
    const [seconds, setSeconds] = useState(0);

    useEffect(() => {
        const interval = setInterval(() => {
            setSeconds(s => s + 1);
        }, 1000);
        return () => clearInterval(interval);
    }, []);

    const formatTime = (totalSeconds) => {
        const m = Math.floor(totalSeconds / 60);
        const s = totalSeconds % 60;
        return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
    };

    return (
        <div className="fixed inset-0 bg-dark/95 backdrop-blur-md z-50 flex flex-col items-center justify-center p-6">
            <div className="text-gray-400 mb-2 text-sm tracking-wider uppercase">Current Focus</div>
            <h2 className="text-4xl md:text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary to-secondary mb-12 text-center">
                {task.title}
            </h2>

            <div className="text-8xl font-mono font-light mb-12 text-white tabular-nums">
                {formatTime(seconds)}
            </div>

            <button
                onClick={() => onFinish(seconds)}
                className="group relative px-8 py-4 bg-red-500/10 text-red-500 rounded-full hover:bg-red-500 hover:text-white transition-all duration-300 flex items-center space-x-3"
            >
                <Square fill="currentColor" size={24} />
                <span className="text-xl">Stop Task</span>
            </button>

            <div className="mt-8 text-gray-500 text-sm">
                Predicted: {Math.round(task.predicted_time)} mins
            </div>
        </div>
    );
}
