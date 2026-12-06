/** GAME START FUNCTION IS AT THE END OF FILE. */

const BUFFER_SIZE = 15;

// Hashes of the sequences required to upload.
const SEQUENCE_HASHES = ['16xlr', '125o0w', '1gdf', 'xfx8xb', '19fy9', '1guo', '19toq', '1f78k', '1rhu', '1rlb', '1rzk', '1bg5sl'];

// Data revealed on upload, encrypted with a key derived from the matching
// sequence, so it can't be read from the page source before solving.
const ENCRYPTED_DATA = ['33D1', '1F5B', '2285', 'FE62', 'C80A', 'C798', '49A2', '60E3', 'F553', '7852', '624B', '9204'];

// Game state
let state;

function freshState() {
    return {
        selectedRow: 0,
        selectedColumn: null,
        bufferSlots: [],
        uploaded: new Set(),
        gameOver: false,
    };
}

function hashInt(str) {
    let hash = 0;
    for (let i = 0; i < str.length; i++) {
        hash = (hash << 5) - hash + str.charCodeAt(i);
        hash |= 0; // Convert to 32bit integer
    }
    return hash >>> 0;
}

const simpleHash = str => hashInt(str).toString(36);

function decrypt(cipher, sequence) {
    const key = hashInt('protocol:' + sequence);
    const out = [];
    for (let j = 0; j < cipher.length / 2; j++) {
        const byte = parseInt(cipher.slice(2 * j, 2 * j + 2), 16) ^ ((key >>> (8 * j)) & 255);
        out.push(byte.toString(16).toUpperCase().padStart(2, '0'));
    }
    return out;
}

function initGame() {
    state = freshState();
    highlightItems();
    document.querySelectorAll('.item').forEach(elem => elem.addEventListener('click', selectItem));
    document.getElementById('reset-button').addEventListener('click', resetGame);
}

function currentLine() {
    return state.selectedRow !== null
        ? document.querySelectorAll(`.row-${state.selectedRow}`)
        : document.querySelectorAll(`.column-${state.selectedColumn}`);
}

function highlightItems() {
    currentLine().forEach(elem => {
        if (!elem.classList.contains('inactive')) {
            elem.classList.add('active');
        }
    });
}

function resetHighlight() {
    currentLine().forEach(elem => elem.classList.remove('active'));
}

function selectItem(e) {
    const cell = e.target;
    if (state.gameOver || !cell.classList.contains('active') || cell.classList.contains('inactive')) {
        return;
    }

    state.bufferSlots.push(cell.innerText);
    updateBufferSlots();

    resetHighlight();
    if (state.selectedColumn === null) {
        state.selectedRow = null;
        state.selectedColumn = Array.from(cell.classList).find(c => c.startsWith('column-')).split('-')[1];
    } else {
        state.selectedColumn = null;
        state.selectedRow = Array.from(cell.classList).find(c => c.startsWith('row-')).split('-')[1];
    }
    cell.classList.add('inactive');
    highlightItems();

    checkSequences();

    if (state.bufferSlots.length === BUFFER_SIZE) {
        state.gameOver = true;
        resetHighlight();
    }
}

function updateBufferSlots() {
    for (let i = 0; i < BUFFER_SIZE; i++) {
        document.getElementById('buffer-box-' + i).innerText = state.bufferSlots[i] || '';
    }
}

function checkSequences() {
    const joined = state.bufferSlots.join('');
    for (let i = 0; i < joined.length; i++) {
        for (let j = i + 1; j <= joined.length; j++) {
            const substring = joined.slice(i, j);
            const hash = simpleHash(substring);
            SEQUENCE_HASHES.forEach((sequenceHash, index) => {
                if (!state.uploaded.has(index) && hash.includes(sequenceHash)) {
                    uploadSequence(index, substring);
                }
            });
        }
    }
}

function uploadSequence(index, sequence) {
    state.uploaded.add(index);
    const row = document.getElementById('sequence-' + index);
    const dataRow = row.querySelector('.sequence-row');
    dataRow.replaceChildren(...decrypt(ENCRYPTED_DATA[index], sequence).map(byte => {
        const div = document.createElement('div');
        div.textContent = byte;
        return div;
    }));
    row.classList.add('done');
}

function resetGame() {
    resetHighlight();
    document.querySelectorAll('.item').forEach(elem => elem.classList.remove('active', 'inactive'));
    document.querySelectorAll('.sequence').forEach(row => {
        row.classList.remove('done');
        row.querySelector('.sequence-row').replaceChildren();
    });
    state = freshState();
    updateBufferSlots();
    highlightItems();
}

// Closure for game start
(function init() {
    initGame();
})();
