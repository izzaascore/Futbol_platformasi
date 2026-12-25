import React from 'react';

export default class AppErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error) {
    console.error('FUTURE application render failed:', error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="min-h-screen bg-[#0B1120] text-white px-6 flex items-center justify-center" role="alert">
          <div className="max-w-md text-center">
            <h1 className="text-2xl font-heading font-black">Sahifa ochilmadi</h1>
            <p className="mt-3 text-sm text-slate-300">Kutilmagan xatolik yuz berdi. Sahifani qayta yuklang yoki bosh sahifaga o‘tining.</p>
            <button
              type="button"
              onClick={() => window.location.assign('/')}
              className="mt-5 min-h-[44px] px-5 rounded-xl bg-white text-black text-sm font-black"
            >
              Bosh sahifa
            </button>
          </div>
        </main>
      );
    }
    return this.props.children;
  }
}
