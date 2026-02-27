# -*- coding: utf-8 -*-
import oss2
import logging
import os
from odoo import models, api

_logger = logging.getLogger(__name__)

class IrAttachment(models.Model):
    _inherit = 'ir.attachment'

    # 定义 OSS 存储的文件夹前缀
    OSS_FOLDER = 'attachments/'

    @api.model
    def _get_oss_bucket(self):
        """ 获取阿里云 OSS 配置 """
        config = self.env['aliyun.oss.config'].sudo().search([('is_active', '=', True)], limit=1)
        if config:
            try:
                auth = oss2.Auth(config.access_key_id, config.access_key_secret)
                return oss2.Bucket(auth, config.endpoint, config.bucket_name)
            except Exception as e:
                _logger.error("OSS 认证失败: %s", e)
        return None

    @api.model
    def _file_write(self, value, checksum):
        """ 写入逻辑：业务文件存入 OSS 文件夹，静态资源存本地 """
        bucket = self._get_oss_bucket()
        
        # 判定是否为静态资源（CSS/JS/Icons 等）
        # 如果把这些存入云端且本地没有，登录页和预览组件会崩溃
        ctx = self.env.context
        is_asset = ctx.get('binary_field_real_user') is None and \
                   any(x in (ctx.get('active_model') or '') for x in ['ir.ui.view', 'ir.asset', 'ir.ui.menu'])

        if bucket and not is_asset:
            try:
                bin_data = value if isinstance(value, bytes) else value.encode()
                # 拼接路径存入云端
                oss_key = self.OSS_FOLDER + checksum
                bucket.put_object(oss_key, bin_data)
                _logger.info("✅ OSS 写入成功: %s", oss_key)
                # 关键：返回带前缀的路径，让数据库 store_fname 记录它
                return oss_key
            except Exception as e:
                _logger.error("❌ OSS 写入异常: %s", e)
        
        # 静态资源或 OSS 故障，回退到本地存储（路径格式类似 26/26db...）
        return super(IrAttachment, self)._file_write(value, checksum)

    @api.model
    def _file_read(self, checksum):
        """ 读取逻辑：支持预览，自动处理路径前缀 """
        bucket = self._get_oss_bucket()
        if bucket and checksum:
            # 路径自适应：
            # 如果 checksum 已经是 'attachments/xxx'，直接使用
            # 如果 checksum 只是哈希值 'xxx'，则拼上前缀
            if checksum.startswith(self.OSS_FOLDER):
                oss_key = checksum
            else:
                oss_key = self.OSS_FOLDER + checksum
            
            try:
                if bucket.object_exists(oss_key):
                    _logger.info("📖 OSS 读取中: %s", oss_key)
                    return bucket.get_object(oss_key).read()
            except Exception as e:
                _logger.error("❌ OSS 读取异常: %s", e)

        # OSS 找不到或未配置，尝试从本地读取（兼容静态资源）
        return super(IrAttachment, self)._file_read(checksum)

    def unlink(self):
        """ 删除逻辑：同步清理云端文件 """
        bucket = self._get_oss_bucket()
        if bucket:
            for rec in self:
                if rec.store_fname and rec.store_fname.startswith(self.OSS_FOLDER):
                    try:
                        bucket.delete_object(rec.store_fname)
                        _logger.info("🗑️ OSS 文件已删除: %s", rec.store_fname)
                    except Exception as e:
                        _logger.error("❌ OSS 删除失败: %s", e)
        return super(IrAttachment, self).unlink()