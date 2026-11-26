import pynvml as nvml
nvml.nvmlInit()
gpu_index = 0
handle = nvml.nvmlDeviceGetHandleByIndex(gpu_index)
mem = nvml.nvmlDeviceGetMemoryInfo(handle)
gpu_util = nvml.nvmlDeviceGetUtilizationRates(handle)
print(mem)
print(gpu_util)