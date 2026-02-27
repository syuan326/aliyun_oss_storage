# -*- coding: utf-8 -*-
from odoo import models, fields

class AliyunOssConfig(models.Model):
    _name = 'aliyun.oss.config'
    _description = 'Aliyun OSS Configuration'

    name = fields.Char(string="Name", default="Aliyun OSS Default", required=True)
    endpoint = fields.Char(string="Endpoint", required=True, help="e.g. oss-cn-hangzhou.aliyuncs.com")
    access_key_id = fields.Char(string="AccessKey ID", required=True)
    access_key_secret = fields.Char(string="AccessKey Secret", required=True)
    bucket_name = fields.Char(string="Bucket Name", required=True)
    is_active = fields.Boolean(string="Active", default=True)

    def action_test_connection(self):
        """测试连接按钮"""
        import oss2
        try:
            auth = oss2.Auth(self.access_key_id, self.access_key_secret)
            bucket = oss2.Bucket(auth, self.endpoint, self.bucket_name)
            # 尝试获取 bucket 元数据以验证权限
            bucket.get_bucket_info()
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {'title': '成功', 'message': 'OSS 连接测试成功！', 'type': 'success'}
            }
        except Exception as e:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {'title': '失败', 'message': f'连接失败: {str(e)}', 'type': 'danger'}
            }