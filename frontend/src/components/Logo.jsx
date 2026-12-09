/**
 * Logo component — Sriramkrupa Clinic
 *
 * variant:
 *   'default'  → horizontal logo on light backgrounds
 *   'dark'     → horizontal logo on dark backgrounds
 *   'white'    → white horizontal logo
 *   'icon'     → square clinic mark
 *   'favicon'  → clinic mark
 *
 * height: px (default 40)
 */
export default function Logo({ variant = 'default', height = 40, className = '' }) {
  const MAP = {
    default: '/sriramkrupa-clinic-logo.svg',
    dark:    '/sriramkrupa-clinic-logo-white.svg',
    white:   '/sriramkrupa-clinic-logo-white.svg',
    icon:    '/sriramkrupa-clinic-mark.svg',
    favicon: '/sriramkrupa-clinic-mark.svg',
  }

  return (
    <img
      src={MAP[variant] ?? MAP.default}
      alt="Sriramkrupa Clinic"
      style={{ height: `${height}px`, width: 'auto', display: 'block', objectFit: 'contain' }}
      className={className}
    />
  )
}
