import React, { useState } from 'react';
import { Check } from 'lucide-react';
import { logTask } from '../lib/api';

export default function CompletionModal({ task, durationSeconds, onClose, onLogged, isDebugMode }) {
    const [focus, setFocus] = useState(80);
    const [loading, setLoading] = useState(false);
    const [manualDurationMin, setManualDurationMin] = useState(durationSeconds / 60);

    const durationMin = durationSeconds / 60;

    // Use manual if in debug mode, otherwise used passed duration
    const effectiveDurationMin = isDebugMode ? manualDurationMin : durationMin;

    const handleSave = async () => {
        setLoading(true);
        // current time ISO
        const now = new Date();
        const end = now.toISOString();
        // start was durationSeconds ago
        const start = new Date(now.getTime() - durationSeconds * 1000).toISOString();

        try {
            await logTask({
                task_id: task.id,
                start_time: start,
                end_time: end,
                duration: effectiveDurationMin,
                focus_level: parseInt(focus)
            });
            onLogged(); // refresh list
            onClose();
        } catch (e) {
            console.error(e);
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-black/80 flex items-center justify-center z-[60] p-4">
            <div className="bg-dark-lighter p-8 rounded-2xl max-w-md w-full border border-gray-700 shadow-2xl relative overflow-hidden">
                {/* Confetti or bg effect could go here */}

                <h2 className="text-2xl font-bold mb-6 text-white text-center">Task Complete!</h2>

                <div className="flex justify-between items-center mb-8 bg-black/20 p-4 rounded-lg">
                    <div className="text-center">
                        <div className="text-gray-400 text-xs uppercase tracking-wider">Actual</div>
                        {isDebugMode ? (
                            <div className="flex items-center">
                                <input
                                    type="number"
                                    value={manualDurationMin}
                                    onChange={e => setManualDurationMin(parseFloat(e.target.value))}
                                    className="bg-gray-800 text-white font-mono text-xl w-20 rounded p-1 text-center border border-primary outline-none"
                                />
                                <span className="ml-1 text-white">m</span>
                            </div>
                        ) : (
                            <div className="text-2xl font-mono text-white">{Math.round(durationMin * 10) / 10}m</div>
                        )}
                    </div>
                    <div className="text-gray-600">vs</div>
                    <div className="text-center">
                        <div className="text-gray-400 text-xs uppercase tracking-wider">Predicted</div>
                        <div className="text-2xl font-mono text-gray-300">{Math.round(task.predicted_time * 10) / 10}m</div>
                    </div>
                </div>

                <div className="mb-8">
                    <label className="block text-sm font-medium text-gray-300 mb-2">
                        How focused were you? ({focus}%)
                    </label>
                    <input
                        type="range"
                        min="10"
                        max="100"
                        step="10"
                        value={focus}
                        onChange={(e) => setFocus(e.target.value)}
                        className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-primary"
                    />
                    <div className="flex justify-between text-xs text-gray-500 mt-1">
                        <span>Distracted</span>
                        <span>In the Zone</span>
                    </div>
                </div>

                <button
                    onClick={handleSave}
                    disabled={loading}
                    className="w-full py-3 bg-primary hover:bg-indigo-500 rounded-xl text-white font-semibold flex items-center justify-center space-x-2 transition"
                >
                    <Check size={20} />
                    <span>Save & Learn</span>
                </button>
            </div>
        </div>
    );
}
