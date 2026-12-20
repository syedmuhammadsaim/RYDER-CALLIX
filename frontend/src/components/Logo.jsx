export default function Logo({ size = 36 }) {
  const r = Math.round(size * 0.31);
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" aria-label="RYDER-CALLIX" role="img">
      <defs>
        <linearGradient id="ryder-logo-g" x1="0" y1="0" x2="36" y2="36">
          <stop offset="0" stopColor="#ff6b8a" />
          <stop offset="0.5" stopColor="#b388ff" />
          <stop offset="1" stopColor="#6ee7c8" />
        </linearGradient>
      </defs>
      <rect width="36" height="36" rx="11" fill="url(#ryder-logo-g)" />
      <rect x="9" y="12" width="3" height="12" rx="1.5" fill="#ffffff" />
      <rect x="14" y="8" width="3" height="20" rx="1.5" fill="#ffffff" />
      <rect x="19" y="10" width="3" height="16" rx="1.5" fill="#ffffff" />
      <rect x="24" y="14" width="3" height="8" rx="1.5" fill="#ffffff" />
    </svg>
  );
}
