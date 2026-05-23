const api = require('../../utils/api.js');

Page({
  data: {
    sessionId: '',
    currentIdiom: null,
    inputValue: '',
    score: 0,
    history: [],
    hints: [],
    message: '',
    resultType: '',
    loading: false,
    gameOver: false,
    winner: '',
    roundCount: 0
  },

  onLoad(options) {
    const app = getApp();
    this.setData({
      sessionId: options.session_id || app.globalData.sessionId
    });

    const eventChannel = this.getOpenerEventChannel();
    if (eventChannel && eventChannel.on) {
      eventChannel.on('gameData', (data) => {
        this.updateGameData(data);
      });
    }

    this.loadGameFromStorage();
  },

  loadGameFromStorage() {
    const gameData = wx.getStorageSync('currentGame');
    if (gameData && gameData.session_id === this.data.sessionId) {
      this.updateGameData(gameData);
    }
  },

  saveGameToStorage(data) {
    wx.setStorageSync('currentGame', {
      session_id: this.data.sessionId,
      current_idiom: data.current_idiom,
      score: data.score,
      history: data.history
    });
  },

  updateGameData(data) {
    const roundCount = Math.floor(data.history.length / 2);
    this.setData({
      currentIdiom: data.current_idiom,
      score: data.score,
      history: data.history,
      roundCount: roundCount,
      gameOver: data.game_over || false,
      winner: data.winner || ''
    });
    this.saveGameToStorage(data);
  },

  onInput(e) {
    this.setData({
      inputValue: e.detail.value.trim(),
      message: '',
      resultType: ''
    });
  },

  onSubmit() {
    const inputValue = this.data.inputValue.trim();
    if (!inputValue) {
      this.showMessage('请输入成语', 'warning');
      return;
    }

    if (inputValue.length < 4) {
      this.showMessage('成语至少需要4个字', 'warning');
      return;
    }

    this.setData({ loading: true, hints: [] });

    api.submitIdiom(inputValue).then(res => {
      this.setData({ loading: false });

      if (res.success) {
        this.showMessage(res.message, 'success');
        this.setData({ inputValue: '' });
        this.updateGameData(res);

        if (res.game_over) {
          wx.removeStorageSync('currentGame');
        }
      } else {
        this.showMessage(res.message, 'error');
        if (res.current_idiom) {
          this.setData({ currentIdiom: res.current_idiom });
        }
      }
    }).catch(err => {
      this.setData({ loading: false });
      console.error('提交失败:', err);
      this.showMessage('网络错误，请重试', 'error');
    });
  },

  showHint() {
    this.setData({ loading: true });

    api.getHint().then(res => {
      this.setData({ loading: false });
      if (res.success) {
        this.setData({
          hints: res.hints || []
        });
        if (res.hints && res.hints.length === 0) {
          this.showMessage('暂无提示，系统也找不到了', 'warning');
        }
      }
    }).catch(err => {
      this.setData({ loading: false });
      console.error('获取提示失败:', err);
    });
  },

  useHint(e) {
    const word = e.currentTarget.dataset.word;
    this.setData({
      inputValue: word,
      hints: []
    });
  },

  showMessage(message, type) {
    this.setData({
      message: message,
      resultType: type
    });
  },

  restartGame() {
    wx.showModal({
      title: '重新开始',
      content: '确定要重新开始一局吗？',
      success: (res) => {
        if (res.confirm) {
          this.doRestart();
        }
      }
    });
  },

  doRestart() {
    this.setData({ loading: true });
    wx.showLoading({ title: '加载中...' });

    api.startGame().then(res => {
      wx.hideLoading();
      this.setData({ loading: false });

      if (res.success) {
        this.setData({
          inputValue: '',
          message: '',
          resultType: '',
          hints: [],
          gameOver: false,
          winner: ''
        });
        this.updateGameData(res);
      } else {
        wx.showToast({
          title: res.message || '启动失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      this.setData({ loading: false });
      console.error('重启游戏失败:', err);
      wx.showToast({
        title: '网络错误',
        icon: 'none'
      });
    });
  },

  goHome() {
    wx.removeStorageSync('currentGame');
    wx.navigateBack();
  },

  onUnload() {
    if (!this.data.gameOver) {
      wx.removeStorageSync('currentGame');
    }
  }
});
