import { icons } from './icons.js';

const TABS = [
  { id: 'moves', href: '#', icon: 'figure', name: 'Động tác' }, { id: 'workouts', href: '#bai-tap', icon: 'list', name: 'Bài của tôi' },
  { id: 'health', href: '#suc-khoe', icon: 'heart', name: 'Sức khoẻ' },
];
export const nav = current => `<nav class="tabs" aria-label="Mục chính">${TABS.map(tab => `<a href="${tab.href}"${tab.id === current ? ' aria-current="page"' : ''}>${icons[tab.icon]}<span>${tab.name}</span></a>`).join('')}</nav>`;
