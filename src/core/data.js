const cache = new Map();

/** Tải JSON một lần rồi giữ lại. Lỗi thì xoá để lần sau tải lại được. */
export function loadJson(path) {
  if (!cache.has(path)) {
    const task = fetch(path).then(response => {
      if (!response.ok) throw new Error(`${path}: ${response.status}`);
      return response.json();
    });
    task.catch(() => cache.delete(path));
    cache.set(path, task);
  }
  return cache.get(path);
}

export const loadIndex = () => loadJson('data/index.json');
export const loadMove = id => loadJson(`data/moves/${id}.json`);
export const loadMuscles = () => loadJson('data/muscles.json');

export async function loadBuffer(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.arrayBuffer();
}

export const picture = {
  cover: id => `assets/moves/${id}/cover.webp`,
  step: (id, index) => `assets/moves/${id}/step-${index + 1}.webp`,
  closeup: (id, index) => `assets/moves/${id}/closeup-${index + 1}.webp`,
};
