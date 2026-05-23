const app = getApp();

const BASE_URL = app.globalData.baseUrl;

function request(options) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header: {
        'content-type': 'application/json',
        ...options.header
      },
      success: (res) => {
        if (res.statusCode >= 200 && res.statusCode < 300) {
          resolve(res.data);
        } else {
          reject(res);
        }
      },
      fail: (err) => {
        reject(err);
        wx.showToast({
          title: '网络错误',
          icon: 'none'
        });
      }
    });
  });
}

function startGame() {
  return request({
    url: '/game/start/',
    method: 'POST',
    data: {
      session_id: app.globalData.sessionId
    }
  });
}

function submitIdiom(userIdiom) {
  return request({
    url: '/game/submit/',
    method: 'POST',
    data: {
      session_id: app.globalData.sessionId,
      user_idiom: userIdiom
    }
  });
}

function getHint() {
  return request({
    url: '/game/hint/',
    method: 'POST',
    data: {
      session_id: app.globalData.sessionId
    }
  });
}

function checkIdiom(word) {
  return request({
    url: '/idioms/check/',
    method: 'GET',
    data: { word }
  });
}

module.exports = {
  startGame,
  submitIdiom,
  getHint,
  checkIdiom,
  request
};
