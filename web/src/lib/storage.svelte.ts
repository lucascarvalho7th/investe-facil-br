// Small persisted state (journey checklist, quiz answers) in localStorage. Nothing leaves the computer.
export function persisted<T>(key: string, initial: T) {
  let stored: T = initial;
  try {
    const raw = localStorage.getItem(`ifb:${key}`);
    if (raw) stored = JSON.parse(raw) as T;
  } catch {
    /* private mode or corrupted value: start fresh */
  }
  const box = $state({ value: stored });
  $effect.root(() => {
    $effect(() => {
      try {
        localStorage.setItem(`ifb:${key}`, JSON.stringify(box.value));
      } catch {
        /* ignore quota / private mode */
      }
    });
  });
  return box;
}
