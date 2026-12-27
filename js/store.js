// What this phone remembers: choices in localStorage, the family's own photos in IndexedDB.

const DEFAULTS = { length: "60", names: true, nod: true, sound: true, off: [], met: [] };

export function loadSettings() {
  try {
    return { ...DEFAULTS, ...JSON.parse(localStorage.getItem("settings")) };
  } catch {
    return { ...DEFAULTS };
  }
}

export function saveSettings(settings) {
  try {
    localStorage.setItem("settings", JSON.stringify(settings));
  } catch {} // private browsing: they last until the page closes
}

function open() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("headsup", 1);
    req.onupgradeneeded = () => req.result.createObjectStore("photos", { keyPath: "id" });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function photos(mode, use) {
  const db = await open();
  try {
    return await new Promise((resolve, reject) => {
      const tx = db.transaction("photos", mode);
      const req = use(tx.objectStore("photos"));
      tx.oncomplete = () => resolve(req.result);
      tx.onerror = tx.onabort = () => reject(tx.error);
    });
  } finally {
    db.close();
  }
}

export const allPhotos = () => photos("readonly", (s) => s.getAll());
export const savePhoto = (photo) => photos("readwrite", (s) => s.put(photo));
export const deletePhoto = (id) => photos("readwrite", (s) => s.delete(id));

const MAX_SIDE = 1100;

/** A photo file shrunk to a JPEG that fills a phone screen, turned the right way up. */
export async function shrink(file) {
  const url = URL.createObjectURL(file);
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const scale = Math.min(1, MAX_SIDE / Math.max(img.naturalWidth, img.naturalHeight));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(img.naturalWidth * scale);
    canvas.height = Math.round(img.naturalHeight * scale);
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise((done) => canvas.toBlob(done, "image/jpeg", 0.85));
    if (!blob) throw new Error("The photo couldn't be saved");
    return blob;
  } finally {
    URL.revokeObjectURL(url);
  }
}
