import React, { useState, useEffect } from 'react';
import { CheckCircle, Dumbbell, Flame, ShieldAlert, Skull } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import VideoWorkspacePlayer from '../components/VideoWorkspacePlayer';
import { API_URL } from '../config';

export default function DailyDrillsPage() {
    const [drills, setDrills] = useState([]);
    const [activeDrillIdx, setActiveDrillIdx] = useState(0);
    const [user, setUser] = useState(null);
    const [completedMessage, setCompletedMessage] = useState(null);
    const [loading, setLoading] = useState(true);

    const isRestReminder = (message) =>
        typeof message === 'string' &&
        (
            message.includes('dangasalik') ||
            message.includes('dam olmoqchi') ||
            message.includes('dam olmoqçi') ||
            message.includes('dam olmoq')
        );

    useEffect(() => {
        const savedUser = localStorage.getItem('talaqCurrentUser');
        if (savedUser) setUser(JSON.parse(savedUser));
        
        fetchDrills();
    }, []);

    const FALLBACK_DRILLS = [
        {
            id: 1,
            title: "Konuslar orasida tezkor slalom dribling",
            duration: "15 daqiqa",
            description: "Tõpni har ikki oyoqda içki va taşqi tomoni bilan nazorat qiliş, tor maydonda tezkor burilişlar.",
            instructions: "5 ta konusni 1 metr oraliqda joylaştiring. Tõpni maksimal tezlikda ilonizi şaklida olib õting. 5 seriya takrorlang.",
            difficulty: "Õrta",
            xp: 150
        },
        {
            id: 2,
            title: "Devor bilan 'Bir teginiş' pas maşqi",
            duration: "10 daqiqa",
            description: "Tõpni tõxtatmasdan devorga qaytariş va birinçi teginiş sifatini oşiriş.",
            instructions: "Devordan 3-4 metr masofada turing. Tõpni ketma-ket õng va çap oyoqda zarba bilan devorga bering. 100 ta aniq pas.",
            difficulty: "Boşlanğiç",
            xp: 100
        },
        {
            id: 3,
            title: "30 metrli portlovçi sprint va buriliş",
            duration: "20 daqiqa",
            description: "Futbolda start tezligini va yakkama-yakka kuraşda ajralib çiqiş qobiliyatini rivojlantiriş.",
            instructions: "10m, 20m, 30m masofalarga maksimal tezlikda sprint qiling, qaytişda asta sekin yuring. 6 marta takrorlang.",
            difficulty: "Yuqori",
            xp: 200
        }
    ];

    const fetchDrills = async () => {
        try {
            const res = await fetch(`${API_URL}/drills`);
            if (res.ok) {
                const data = await res.json();
                if (data && data.length > 0) {
                    setDrills(data);
                    setActiveDrillIdx(0);
                    return;
                }
            }
            setDrills(FALLBACK_DRILLS);
            setActiveDrillIdx(0);
        } catch (error) {
            setDrills(FALLBACK_DRILLS);
            setActiveDrillIdx(0);
        } finally {
            setLoading(false);
        }
    };

    const handleCompleteDrill = async () => {
        if (!user) return alert("Avval tizimga kiring!");
        
        try {
            const res = await fetch(`${API_URL}/users/${user.id}/drills/complete`, { method: 'POST' });
            const data = await res.json();
            
            // Update local user state
            const updatedUser = { ...user, streak: data.streak, discipline_score: data.discipline_score };
            setUser(updatedUser);
            localStorage.setItem('talaqCurrentUser', JSON.stringify(updatedUser));
            
            setCompletedMessage(data.message);
            setTimeout(() => setCompletedMessage(null), 5000);
        } catch (error) {
            console.error("Xato:", error);
        }
    };

    if (loading) return <div className="text-center py-20 text-amber-500 font-bold uppercase">Yuklanmoqda...</div>;

    return (
        <div className="max-w-5xl mx-auto px-4 py-8 animate-fade-in">
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
                <div>
                    <h1 className="text-3xl font-bold text-white uppercase tracking-tight flex items-center gap-3">
                        Future <span className="text-amber-500">Daily</span> <Dumbbell className="w-6 h-6 text-amber-500"/>
                    </h1>
                    <p className="text-stone-400 text-sm font-light">Anjomlarsiz kundalik maşğulotlar tizimi</p>
                </div>

                {user && (
                    <div className="flex gap-4">
                        <div className="bg-stone-900 border border-white/10 px-4 py-2 rounded-sm flex items-center gap-2">
                            <Flame className={`w-5 h-5 ${user.streak > 0 ? 'text-amber-500' : 'text-stone-600'}`} />
                            <div>
                                <span className="block text-[10px] font-bold text-stone-500 uppercase tracking-widest">Streak</span>
                                <span className="text-lg font-black text-white leading-none">{user.streak} kun</span>
                            </div>
                        </div>
                        <div className="bg-stone-900 border border-white/10 px-4 py-2 rounded-sm flex items-center gap-2">
                            <ShieldAlert className={`w-5 h-5 ${user.discipline_score >= 80 ? 'text-emerald-500' : user.discipline_score >= 50 ? 'text-amber-500' : 'text-red-500'}`} />
                            <div>
                                <span className="block text-[10px] font-bold text-stone-500 uppercase tracking-widest">Intizom</span>
                                <span className="text-lg font-black text-white leading-none">{user.discipline_score}/100</span>
                            </div>
                        </div>
                    </div>
                )}
            </div>

            <AnimatePresence>
                {completedMessage && (
                    <motion.div 
                        initial={{ opacity: 0, y: -20 }} 
                        animate={{ opacity: 1, y: 0 }} 
                        exit={{ opacity: 0 }}
                        className={`p-4 mb-6 rounded-sm border font-bold text-sm flex items-start gap-3 ${isRestReminder(completedMessage) ? 'bg-red-500/10 border-red-500 text-red-500' : 'bg-emerald-500/10 border-emerald-500 text-emerald-500'}`}
                    >
                        {isRestReminder(completedMessage) ? <Skull className="w-5 h-5 shrink-0" /> : <CheckCircle className="w-5 h-5 shrink-0" />}
                        {completedMessage}
                    </motion.div>
                )}
            </AnimatePresence>

            <VideoWorkspacePlayer
                mode="drill"
                items={drills.map((d) => ({
                    ...d,
                    description: d.description || d.instructions,
                }))}
                activeIndex={activeDrillIdx}
                onSelectIndex={setActiveDrillIdx}
                playlistTitle="Bugungi Maşqlar"
                emptyTitle="Bugun uçun maşqlar topilmadi"
                emptySubtitle="Maşğulotlar rõyxati tez orada yangilanadi."
                extraActionSlot={() => (
                    <button
                        type="button"
                        onClick={handleCompleteDrill}
                        className="w-full py-3.5 bg-amber-600 hover:bg-amber-500 text-white font-bold text-xs uppercase tracking-widest transition-all rounded-xl flex items-center justify-center gap-2 shadow-[0_0_20px_rgba(217,119,6,0.2)]"
                    >
                        <CheckCircle className="w-5 h-5" /> Maşqni Bajarib Bõldim
                    </button>
                )}
            />
        </div>
    );
}