// semantic IDs. The G-buffer keeps them in the alpha channel of the colour.
export const NAMES = ['SKY', 'SEA', 'GROUND', 'PATH', 'WALL', 'ROOF', 'WIN', 'DOOR', 'SHUT', 'LEAF', 'CYP', 'PINE', 'TRUNK', 'FLOWER', 'ROCK', 'MOUNT', 'HILL', 'TWALL', 'TROOF', 'HULL', 'SAIL', 'DOG', 'COLLAR', 'DARK', 'TERR', 'GATE', 'PORTAL', 'GRASS', 'PERSON', 'EXTRA', 'EXTRB', 'EXTRC', 'TONGUE'];
export const ID = Object.fromEntries(NAMES.map((n, i) => [n, i]));
