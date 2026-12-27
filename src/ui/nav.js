import { icons } from './icons.js';

const TABS = [
  { id: 'moves', href: '#', icon: 'figure', name: 'Động tác' }, { id: 'workouts', href: '#bai-tap', icon: 'list', name: 'Bài của tôi' },
  { id: 'plan', href: '#lich', icon: 'calendar', name: 'Lịch tập' }, { id: 'health', href: '#suc-khoe', icon: 'heart', name: 'Sức khoẻ' },
];
export const nav = current => `<nav class="tabs" aria-label="Mục chính">${TABS.map(tab => `<a href="${tab.href}"${tab.id === current ? ' aria-current="page"' : ''}>${icons[tab.icon]}<span>${tab.name}</span></a>`).join('')}</nav>`;

const PLAN_TABS = [{ id: 'week', href: '#lich', name: 'Lịch tuần' }, { id: 'journal', href: '#nhat-ky', name: 'Nhật ký' }, { id: 'progress', href: '#tien-bo', name: 'Tiến bộ' }];
/** Ba trang trong mục Lịch tập. */
export const planNav = current => `<nav class="plan-tabs" aria-label="Lịch tập">${PLAN_TABS.map(tab => `<a href="${tab.href}"${tab.id === current ? ' aria-current="page"' : ''}>${tab.name}</a>`).join('')}</nav>`;
