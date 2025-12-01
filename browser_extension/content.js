// content.js

let askButton = null;

document.addEventListener('mouseup', () => {
    const selection = window.getSelection();
    const selectedText = selection.toString().trim();

    if (selectedText.length > 0) {
        showAskButton(selection);
    } else {
        removeAskButton();
    }
});

document.addEventListener('selectionchange', () => {
    const selection = window.getSelection();
    if (selection.toString().trim().length === 0) {
        removeAskButton();
    }
});

function showAskButton(selection) {
    if (askButton) return; // Button already exists

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();

    // Create container for the input bar
    askButton = document.createElement('div');
    askButton.style.position = 'absolute';
    askButton.style.top = `${window.scrollY + rect.bottom + 10}px`;
    askButton.style.left = `${window.scrollX + rect.left}px`;
    askButton.style.zIndex = '10000';
    askButton.style.display = 'flex';
    askButton.style.alignItems = 'center';
    askButton.style.backgroundColor = 'white';
    askButton.style.borderRadius = '30px';
    askButton.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
    askButton.style.padding = '5px 10px';
    askButton.style.fontFamily = 'Arial, sans-serif';
    askButton.style.border = '1px solid #e0e0e0';
    askButton.style.minWidth = '300px';

    // Icon
    const icon = document.createElement('span');
    icon.textContent = '✨';
    icon.style.fontSize = '16px';
    icon.style.marginRight = '8px';
    askButton.appendChild(icon);

    // Input Field
    const input = document.createElement('input');
    input.type = 'text';
    input.placeholder = 'Ask AI about this text...';
    input.style.border = 'none';
    input.style.outline = 'none';
    input.style.fontSize = '14px';
    input.style.flexGrow = '1';
    input.style.color = '#333';
    input.style.backgroundColor = 'transparent';
    
    // Handle Enter key
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            submitQuery(selection.toString().trim(), input.value.trim());
        }
    });
    
    // Prevent mouseup from closing the bar when clicking inside input
    input.addEventListener('mouseup', (e) => e.stopPropagation());
    
    askButton.appendChild(input);

    // Send Button
    const sendBtn = document.createElement('button');
    sendBtn.innerHTML = '&#10148;'; // Arrow icon
    sendBtn.style.border = 'none';
    sendBtn.style.background = 'none';
    sendBtn.style.color = '#007bff';
    sendBtn.style.fontSize = '18px';
    sendBtn.style.cursor = 'pointer';
    sendBtn.style.marginLeft = '8px';
    sendBtn.style.padding = '0 5px';
    
    sendBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        submitQuery(selection.toString().trim(), input.value.trim());
    });
    
    askButton.appendChild(sendBtn);

    // Prevent deselection when clicking on the bar
    askButton.addEventListener('mousedown', (e) => {
        e.stopPropagation();
    });
    askButton.addEventListener('mouseup', (e) => {
        e.stopPropagation();
    });

    document.body.appendChild(askButton);
    
    // Focus input
    setTimeout(() => input.focus(), 0);
}

function submitQuery(context, question) {
    if (!context) return;
    // If question is empty, we can still send it (maybe just to open the window)
    // But typically we want a question. If empty, maybe default to "Summarize this" or just open.
    // For now, let's send whatever is there.
    
    chrome.runtime.sendMessage({ 
        type: "QUERY_AI", 
        context: context,
        question: question 
    });
    removeAskButton();
}

function removeAskButton() {
    if (askButton) {
        askButton.remove();
        askButton = null;
    }
}
