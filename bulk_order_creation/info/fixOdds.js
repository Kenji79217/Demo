const fs = require('fs');
const p = 'gameB.json'; // 如果檔名或路徑不同，這裡自行修改

let t = fs.readFileSync(p, 'utf8');

// 這裡只寫了一個「普通的」正則語法，不用多重跳脫
const re = /"Odds":\s*\[\s*"([^"]+)"\s*\]/g;

// 把 [ "9.85" ] 這種型態換成 ["9.85"]
t = t.replace(re, '"Odds": ["$1"]');

fs.writeFileSync(p, t, 'utf8');
console.log('✅ Odds 格式修正完成！');
