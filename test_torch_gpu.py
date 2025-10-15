import torch, sys
print('python:', sys.executable)
print('torch', torch.__version__)
print('torch.version.cuda =', torch.version.cuda)
print('cuda_available =', torch.cuda.is_available())
if torch.cuda.is_available():
    x = torch.randn(2,3).cuda()
    print('device', x.device, '->', x[0])
else:
    x = torch.randn(2,3)
    print('no cuda, op ->', x[0])
