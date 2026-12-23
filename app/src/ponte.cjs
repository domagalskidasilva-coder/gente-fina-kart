const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('kartApp', { sair: () => ipcRenderer.send('sair'), cheia: () => ipcRenderer.send('cheia') });
