export function Logo({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 32 32"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden
    >
      <rect width="32" height="32" rx="8" fill="#4f46e5" />
      <circle cx="14" cy="14" r="6.5" stroke="white" strokeWidth="2.2" />
      <path
        d="M19 19L25 25"
        stroke="white"
        strokeWidth="2.2"
        strokeLinecap="round"
      />
      <path d="M11 14h6M14 11v6" stroke="white" strokeWidth="1.6" strokeLinecap="round" />
    </svg>
  );
}
