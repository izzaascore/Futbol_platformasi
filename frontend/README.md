# FUTURE frontend

React 19, Vite, Tailwind CSS 4 va React Router asosidagi FUTURE futbolchi/skaut platformasi.

## Lokal ishga tushirish

```powershell
npm ci
npm run dev
```

Frontend Vite orqali `http://localhost:5173` da ochiladi. Backendni alohida terminalda loyiha ildizidan ishga tushiring:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Vite lokal backend uchun `http://localhost:8000` manzilidan foydalanadi. Boshqa muhitlarda `VITE_API_URL` orqali API manzilini sozlash mumkin. Maxfiy qiymatlarni frontend o'zgaruvchilariga qo'ymang: `VITE_*` qiymatlari brauzer bundle'ida ko'rinadi.

## Tekshiruvlar va build

```powershell
npm run lint -- src
npm run build
```

Build `dist/` ichiga yoziladi. Render backend bu katalogni tarqatsa, yangi build assetlarini ham deploy qiluvchi jarayonga yetkazish kerak.
