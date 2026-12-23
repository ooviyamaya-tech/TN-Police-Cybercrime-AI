export default function Crest({ size = 32 }) {
  return (
    <div className="crest" style={{ width: size, height: size, borderRadius: Math.round(size * 0.27) }}>
      <svg width={size * 0.66} height={size * 0.66} viewBox="0 0 64 64" fill="none" aria-hidden="true">
        <path d="M32 4 8 13v20c0 16 10 25 24 29 14-4 24-13 24-29V13L32 4Z" fill="#ffffff" fillOpacity="0.16" stroke="#DBEAFE" strokeWidth="2.5" />
        <path d="M32 12 15 18v15c0 11 7 18 17 21 10-3 17-10 17-21V18L32 12Z" fill="#ffffff" />
        <circle cx="32" cy="29" r="8" fill="#0B213F" />
        <path d="M32 24v10M27 29h10" stroke="#38BDF8" strokeWidth="2.2" strokeLinecap="round" />
        <path d="M22 45c4-3 7-4 10-4s6 1 10 4" stroke="#0B213F" strokeWidth="2.5" strokeLinecap="round" />
      </svg>
    </div>
  )
}
