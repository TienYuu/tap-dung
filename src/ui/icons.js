const icon = body => `<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;

export const icons = {
  back: icon('<path d="M15 5l-7 7 7 7"/>'),
  play: icon('<path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/>'),
  pause: icon('<path d="M8.5 5.5v13M15.5 5.5v13" stroke-width="3"/>'),
  chain: icon('<path d="M4.5 6l6 6-6 6M12.5 6l6 6-6 6"/>'),
  slow: icon('<circle cx="12" cy="13" r="7.5"/><path d="M12 13l3-3M9.5 2.5h5"/>'),
  view: icon('<path d="M20 12a8 8 0 1 1-2.6-5.9"/><path d="M20.5 3v4.5H16"/>'),
  mirror: icon('<path d="M12 3v18" stroke-dasharray="2.5 2.5"/><path d="M8.5 7L3 17h5.500zM15.500 7L21 17h-5.500z"/>'),
  muscle: icon('<path d="M5 19c0-6 1-10 4-13l3 1-.6 3.300c4-.8 8 1.200 8 5 0 2.800-2.400 4.200-6.400 4.200-3 0-5-.2-8-.500z"/>'),
  body: icon('<path d="M8.500 3.500c0 1.500-3.500 1.500-4.500 4 .8 2.500 2.500 3 3 5.500.4 2.500-1 4.500-1 7.500h12c0-3-1.400-5-1-7.500.500-2.500 2.200-3 3-5.500-1-2.500-4.500-2.500-4.500-4-1 1.500-6 1.500-7 0z"/>'),
  shirt: icon('<path d="M8.500 4L3 7.500l2 4.500 2-1v9h10v-9l2 1 2-4.500L15.500 4c-1 2-6 2-7 0z"/><path d="M12 5.500V20"/>'),
  figure: icon('<circle cx="12" cy="4.500" r="2"/><path d="M3.500 9.500l5.500-.5h6l5.500-2M9 9l.5 5.500L6 20.500M15 9l-.5 5.500L18 20.500M9.500 14.500h5"/>'),
  heart: icon('<path d="M12 20S4 15 4 9.200A4.200 4.200 0 0 1 12 7.300 4.200 4.200 0 0 1 20 9.200C20 15 12 20 12 20z"/><path d="M4.500 12H9l1.500-2.500 2.500 4.500 1.300-2h5.200"/>'),
  list: icon('<path d="M9.500 6H20M9.500 12H20M9.500 18H20"/><path d="M4.500 6h.01M4.500 12h.01M4.500 18h.01" stroke-width="3"/>'),
  plus: icon('<path d="M12 5v14M5 12h14"/>'),
  check: icon('<path d="M5 12.500l4.500 4.500L19 7.500" stroke-width="2.600"/>'),
  grip: icon('<path d="M5 9h14M5 15h14"/>'),
  previous: icon('<path d="M18 6v12l-9-6z" fill="currentColor"/><path d="M6 6v12" stroke-width="2.600"/>'),
  skip: icon('<path d="M6 6v12l9-6z" fill="currentColor"/><path d="M18 6v12" stroke-width="2.600"/>'),
  close: icon('<path d="M6.500 6.500l11 11M17.500 6.500l-11 11"/>'),
  speak: icon('<path d="M4 9.500v5h3.500L12 18.500v-13L7.500 9.500z"/><path d="M15.500 9a4 4 0 0 1 0 6M18 6.500a7.500 7.500 0 0 1 0 11"/>'),
};
