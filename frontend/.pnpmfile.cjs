// pnpm hooks 文件
// 可用于自定义依赖解析逻辑

function readPackage(pkg) {
  // 在这里可以修改依赖关系
  return pkg;
}

module.exports = {
  hooks: {
    readPackage
  }
};
