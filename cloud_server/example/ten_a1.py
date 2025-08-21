# coding: utf8

from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.cvm.v20170312 import cvm_client, models
try:
    cred = credential.Credential("a", "a")
    httpProfile = HttpProfile()
    httpProfile.endpoint = "cvm.tencentcloudapi.com"

    clientProfile = ClientProfile()
    clientProfile.httpProfile = httpProfile
    client = cvm_client.CvmClient(cred, "", clientProfile)

    req = models.AllocateHostsRequest()
    params = '{}'
    req.from_json_string(params)

    resp = client.AllocateHosts(req)
    print(resp.to_json_string())

except TencentCloudSDKException as err:
    print(err)