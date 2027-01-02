<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# render.vulkan.vk

The part of Vulkan Whirlwind calls, loaded while the program runs. The
Vulkan loader library hands out one function, `vkGetInstanceProcAddr`;
every other entry point is looked up through it, first for the instance
and then for the device.

Dispatchable handles (instance, physical device, device, queue, command
buffer) are pointers, `raw*`; every other handle is a 64-bit value, `u64`.

## VK_SUCCESS

```fun
pub const u32 VK_SUCCESS        = 0;
```

## VK_SUBOPTIMAL_KHR

```fun
pub const i32 VK_SUBOPTIMAL_KHR = 1000001003;
```

## VK_ERROR_OUT_OF_DATE_KHR

```fun
pub const i32 VK_ERROR_OUT_OF_DATE_KHR = -1000001004;
```

## VK_NO_TIMEOUT

```fun
pub const u64 VK_NO_TIMEOUT     = 0xFFFFFFFFFFFFFFFF;
```

## VK_QUEUE_FAMILY_IGNORED

```fun
pub const u32 VK_QUEUE_FAMILY_IGNORED = 0xFFFFFFFF;
```

## VK_TRUE

```fun
pub const u32 VK_TRUE           = 1;
```

## VK_STRUCTURE_TYPE_APPLICATION_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_APPLICATION_INFO = 0;
```

## VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO = 1;
```

## VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO = 2;
```

## VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO = 3;
```

## VK_STRUCTURE_TYPE_SUBMIT_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SUBMIT_INFO = 4;
```

## VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO = 5;
```

## VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO = 9;
```

## VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO = 12;
```

## VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO = 15;
```

## VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO = 39;
```

## VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO = 40;
```

## VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO = 42;
```

## VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER

```fun
pub const u32 VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER = 45;
```

## VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO = 14;
```

## VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO = 16;
```

## VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO = 18;
```

## VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO = 19;
```

## VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO = 20;
```

## VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO = 22;
```

## VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO = 23;
```

## VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO = 24;
```

## VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO = 26;
```

## VK_STRUCTURE_TYPE_PIPELINE_DYNAMIC_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_DYNAMIC_STATE_CREATE_INFO = 27;
```

## VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO = 28;
```

## VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO = 30;
```

## VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO = 31;
```

## VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO = 32;
```

## VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO = 33;
```

## VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO = 11;
```

## VK_QUERY_TYPE_TIMESTAMP

```fun
pub const u32 VK_QUERY_TYPE_TIMESTAMP = 2;
```

## VK_QUERY_RESULT_64_BIT

```fun
pub const u32 VK_QUERY_RESULT_64_BIT = 0x00000001;
```

## VK_QUERY_RESULT_WAIT_BIT

```fun
pub const u32 VK_QUERY_RESULT_WAIT_BIT = 0x00000002;
```

## VK_TIMESTAMP_PERIOD_OFFSET

```fun
pub const num VK_TIMESTAMP_PERIOD_OFFSET = 720;
```

Where `timestampPeriod`, the nanoseconds a timestamp counts, sits in
`VkPhysicalDeviceProperties`, inside its limits.

## VK_MAX_STORAGE_BUFFER_RANGE_OFFSET

```fun
pub const num VK_MAX_STORAGE_BUFFER_RANGE_OFFSET = 324;
```

And `maxStorageBufferRange`, the most bytes one storage buffer binding
may span.

## VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO = 34;
```

## VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET

```fun
pub const u32 VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET = 35;
```

## VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR = 1000001000;
```

## VK_STRUCTURE_TYPE_PRESENT_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_PRESENT_INFO_KHR = 1000001001;
```

## VK_STRUCTURE_TYPE_RENDERING_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_RENDERING_INFO = 1000044000;
```

## VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO = 1000044001;
```

## VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO = 1000044002;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DYNAMIC_RENDERING_FEATURES

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DYNAMIC_RENDERING_FEATURES = 1000044003;
```

## VK_STRUCTURE_TYPE_SEMAPHORE_TYPE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SEMAPHORE_TYPE_CREATE_INFO = 1000207002;
```

## VK_STRUCTURE_TYPE_TIMELINE_SEMAPHORE_SUBMIT_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_TIMELINE_SEMAPHORE_SUBMIT_INFO = 1000207003;
```

## VK_STRUCTURE_TYPE_SEMAPHORE_WAIT_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_SEMAPHORE_WAIT_INFO = 1000207004;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2 = 1000059000;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES = 51;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAGMENT_SHADER_BARYCENTRIC_FEATURES_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAGMENT_SHADER_BARYCENTRIC_FEATURES_KHR
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR = 1000348013;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_FEATURES_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ACCELERATION_STRUCTURE_FEATURES_KHR = 1000150013;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MESH_SHADER_FEATURES_EXT

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MESH_SHADER_FEATURES_EXT = 1000328000;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MESH_SHADER_PROPERTIES_EXT

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MESH_SHADER_PROPERTIES_EXT = 1000328001;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2 = 1000059001;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_PROPERTIES_2

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_PROPERTIES_2 = 1000059006;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_BUDGET_PROPERTIES_EXT

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_BUDGET_PROPERTIES_EXT = 1000237000;
```

## VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SUBGROUP_SIZE_CONTROL_FEATURES

```fun
pub const u32 VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SUBGROUP_SIZE_CONTROL_FEATURES = 1000225002;
```

## VK_FEATURE_MULTI_DRAW_INDIRECT

```fun
pub const num VK_FEATURE_MULTI_DRAW_INDIRECT = 9;
```

Where features Whirlwind reads sit among the flags of
`VkPhysicalDeviceFeatures` and `VkPhysicalDeviceVulkan12Features`.

## VK_FEATURE_TEXTURE_COMPRESSION_BC

```fun
pub const num VK_FEATURE_TEXTURE_COMPRESSION_BC = 22;
```

## VK_FEATURE_FRAGMENT_STORES_AND_ATOMICS

```fun
pub const num VK_FEATURE_FRAGMENT_STORES_AND_ATOMICS = 26;
```

## VK_FEATURE_SHADER_SAMPLED_IMAGE_ARRAY_DYNAMIC_INDEXING

```fun
pub const num VK_FEATURE_SHADER_SAMPLED_IMAGE_ARRAY_DYNAMIC_INDEXING = 34;
```

## VK_FEATURE_SHADER_INT64

```fun
pub const num VK_FEATURE_SHADER_INT64 = 40;
```

## VK12_FEATURE_DRAW_INDIRECT_COUNT

```fun
pub const num VK12_FEATURE_DRAW_INDIRECT_COUNT = 1;
```

## VK12_FEATURE_SHADER_BUFFER_INT64_ATOMICS

```fun
pub const num VK12_FEATURE_SHADER_BUFFER_INT64_ATOMICS = 5;
```

## VK12_FEATURE_SHADER_SAMPLED_IMAGE_ARRAY_NON_UNIFORM_INDEXING

```fun
pub const num VK12_FEATURE_SHADER_SAMPLED_IMAGE_ARRAY_NON_UNIFORM_INDEXING = 14;
```

## VK12_FEATURE_TIMELINE_SEMAPHORE

```fun
pub const num VK12_FEATURE_TIMELINE_SEMAPHORE = 37;
```

## VK_FEATURE_SHADER_STORAGE_IMAGE_READ_WITHOUT_FORMAT

```fun
pub const num VK_FEATURE_SHADER_STORAGE_IMAGE_READ_WITHOUT_FORMAT = 31;
```

## VK_FEATURE_SHADER_STORAGE_IMAGE_WRITE_WITHOUT_FORMAT

```fun
pub const num VK_FEATURE_SHADER_STORAGE_IMAGE_WRITE_WITHOUT_FORMAT = 32;
```

## VK_FEATURE_SHADER_INT16

```fun
pub const num VK_FEATURE_SHADER_INT16 = 41;
```

## VK12_FEATURE_SHADER_FLOAT16

```fun
pub const num VK12_FEATURE_SHADER_FLOAT16 = 7;
```

## VK12_FEATURE_SHADER_SUBGROUP_EXTENDED_TYPES

```fun
pub const num VK12_FEATURE_SHADER_SUBGROUP_EXTENDED_TYPES = 34;
```

## VK_SHADER_STAGE_VERTEX_BIT

```fun
pub const u32 VK_SHADER_STAGE_VERTEX_BIT = 0x00000001;
```

## VK_SHADER_STAGE_FRAGMENT_BIT

```fun
pub const u32 VK_SHADER_STAGE_FRAGMENT_BIT = 0x00000010;
```

## VK_SHADER_STAGE_COMPUTE_BIT

```fun
pub const u32 VK_SHADER_STAGE_COMPUTE_BIT = 0x00000020;
```

## VK_FORMAT_R32G32_SFLOAT

```fun
pub const u32 VK_FORMAT_R32G32_SFLOAT = 103;
```

## VK_FORMAT_R32_SFLOAT

```fun
pub const u32 VK_FORMAT_R32_SFLOAT = 100;
```

## VK_FORMAT_R16G16B16A16_SFLOAT

```fun
pub const u32 VK_FORMAT_R16G16B16A16_SFLOAT = 97;
```

## VK_FORMAT_R16G16_SFLOAT

```fun
pub const u32 VK_FORMAT_R16G16_SFLOAT = 83;
```

## VK_FORMAT_R8_UNORM

```fun
pub const u32 VK_FORMAT_R8_UNORM = 9;
```

## VK_FORMAT_R32G32B32_SFLOAT

```fun
pub const u32 VK_FORMAT_R32G32B32_SFLOAT = 106;
```

## VK_FORMAT_R32G32B32A32_SFLOAT

```fun
pub const u32 VK_FORMAT_R32G32B32A32_SFLOAT = 109;
```

## VK_VERTEX_INPUT_RATE_VERTEX

```fun
pub const u32 VK_VERTEX_INPUT_RATE_VERTEX = 0;
```

## VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST

```fun
pub const u32 VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST = 3;
```

## VK_POLYGON_MODE_FILL

```fun
pub const u32 VK_POLYGON_MODE_FILL = 0;
```

## VK_CULL_MODE_NONE

```fun
pub const u32 VK_CULL_MODE_NONE = 0;
```

## VK_CULL_MODE_BACK_BIT

```fun
pub const u32 VK_CULL_MODE_BACK_BIT = 0x00000002;
```

## VK_FORMAT_D32_SFLOAT

```fun
pub const u32 VK_FORMAT_D32_SFLOAT = 126;
```

## VK_COMPARE_OP_LESS

```fun
pub const u32 VK_COMPARE_OP_LESS = 1;
```

## VK_COMPARE_OP_LESS_OR_EQUAL

```fun
pub const u32 VK_COMPARE_OP_LESS_OR_EQUAL = 3;
```

## VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO = 25;
```

## VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER

```fun
pub const u32 VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER = 6;
```

## VK_BUFFER_USAGE_UNIFORM_BUFFER_BIT

```fun
pub const u32 VK_BUFFER_USAGE_UNIFORM_BUFFER_BIT = 0x00000010;
```

## VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT

```fun
pub const u32 VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT = 0x00000020;
```

## VK_IMAGE_ASPECT_DEPTH_BIT

```fun
pub const u32 VK_IMAGE_ASPECT_DEPTH_BIT = 0x00000002;
```

## VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL

```fun
pub const u32 VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL = 3;
```

## VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_READ_BIT

```fun
pub const u32 VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_READ_BIT = 0x00000200;
```

## VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT

```fun
pub const u32 VK_ACCESS_DEPTH_STENCIL_ATTACHMENT_WRITE_BIT = 0x00000400;
```

## VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_EARLY_FRAGMENT_TESTS_BIT = 0x00000100;
```

## VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_LATE_FRAGMENT_TESTS_BIT = 0x00000200;
```

## VK_FRONT_FACE_COUNTER_CLOCKWISE

```fun
pub const u32 VK_FRONT_FACE_COUNTER_CLOCKWISE = 0;
```

## VK_SAMPLE_COUNT_1_BIT

```fun
pub const u32 VK_SAMPLE_COUNT_1_BIT = 0x00000001;
```

## VK_BLEND_FACTOR_ZERO

```fun
pub const u32 VK_BLEND_FACTOR_ZERO = 0;
```

## VK_BLEND_FACTOR_ONE

```fun
pub const u32 VK_BLEND_FACTOR_ONE = 1;
```

## VK_BLEND_FACTOR_SRC_ALPHA

```fun
pub const u32 VK_BLEND_FACTOR_SRC_ALPHA = 6;
```

## VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA

```fun
pub const u32 VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA = 7;
```

## VK_BLEND_OP_ADD

```fun
pub const u32 VK_BLEND_OP_ADD   = 0;
```

## VK_COLOR_COMPONENT_RGBA

```fun
pub const u32 VK_COLOR_COMPONENT_RGBA = 0x0000000F;
```

## VK_DYNAMIC_STATE_VIEWPORT

```fun
pub const u32 VK_DYNAMIC_STATE_VIEWPORT = 0;
```

## VK_DYNAMIC_STATE_SCISSOR

```fun
pub const u32 VK_DYNAMIC_STATE_SCISSOR = 1;
```

## VK_PIPELINE_BIND_POINT_GRAPHICS

```fun
pub const u32 VK_PIPELINE_BIND_POINT_GRAPHICS = 0;
```

## VK_PIPELINE_BIND_POINT_COMPUTE

```fun
pub const u32 VK_PIPELINE_BIND_POINT_COMPUTE = 1;
```

## VK_BUFFER_USAGE_STORAGE_BUFFER_BIT

```fun
pub const u32 VK_BUFFER_USAGE_STORAGE_BUFFER_BIT = 0x00000020;
```

## VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT

```fun
pub const u32 VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT = 0x00000100;
```

## VK_DESCRIPTOR_TYPE_STORAGE_BUFFER

```fun
pub const u32 VK_DESCRIPTOR_TYPE_STORAGE_BUFFER = 7;
```

## VK_DESCRIPTOR_TYPE_STORAGE_IMAGE

```fun
pub const u32 VK_DESCRIPTOR_TYPE_STORAGE_IMAGE = 3;
```

## VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO = 29;
```

## VK_STRUCTURE_TYPE_BUFFER_MEMORY_BARRIER

```fun
pub const u32 VK_STRUCTURE_TYPE_BUFFER_MEMORY_BARRIER = 44;
```

## VK_STRUCTURE_TYPE_MEMORY_BARRIER

```fun
pub const u32 VK_STRUCTURE_TYPE_MEMORY_BARRIER = 46;
```

## VK_WHOLE_SIZE

```fun
pub const u64 VK_WHOLE_SIZE     = 0xFFFFFFFFFFFFFFFF;
```

## VK_ACCESS_INDIRECT_COMMAND_READ_BIT

```fun
pub const u32 VK_ACCESS_INDIRECT_COMMAND_READ_BIT = 0x00000001;
```

## VK_ACCESS_VERTEX_ATTRIBUTE_READ_BIT

```fun
pub const u32 VK_ACCESS_VERTEX_ATTRIBUTE_READ_BIT = 0x00000004;
```

## VK_ACCESS_SHADER_WRITE_BIT

```fun
pub const u32 VK_ACCESS_SHADER_WRITE_BIT = 0x00000040;
```

## VK_PIPELINE_STAGE_DRAW_INDIRECT_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_DRAW_INDIRECT_BIT = 0x00000002;
```

## VK_PIPELINE_STAGE_VERTEX_INPUT_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_VERTEX_INPUT_BIT = 0x00000004;
```

## VK_PIPELINE_STAGE_VERTEX_SHADER_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_VERTEX_SHADER_BIT = 0x00000008;
```

## VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT = 0x00000800;
```

## VK_BUFFER_USAGE_INDEX_BUFFER_BIT

```fun
pub const u32 VK_BUFFER_USAGE_INDEX_BUFFER_BIT = 0x00000040;
```

## VK_ACCESS_INDEX_READ_BIT

```fun
pub const u32 VK_ACCESS_INDEX_READ_BIT = 0x00000002;
```

## VK_ACCESS_UNIFORM_READ_BIT

```fun
pub const u32 VK_ACCESS_UNIFORM_READ_BIT = 0x00000008;
```

## VK_BUFFER_USAGE_VERTEX_BUFFER_BIT

```fun
pub const u32 VK_BUFFER_USAGE_VERTEX_BUFFER_BIT = 0x00000080;
```

## VK_INDEX_TYPE_UINT16

```fun
pub const u32 VK_INDEX_TYPE_UINT16 = 0;
```

## VK_INDEX_TYPE_UINT32

```fun
pub const u32 VK_INDEX_TYPE_UINT32 = 1;
```

## VK_BUFFER_USAGE_TRANSFER_SRC_BIT

```fun
pub const u32 VK_BUFFER_USAGE_TRANSFER_SRC_BIT = 0x00000001;
```

## VK_IMAGE_USAGE_TRANSFER_DST_BIT

```fun
pub const u32 VK_IMAGE_USAGE_TRANSFER_DST_BIT = 0x00000002;
```

## VK_IMAGE_USAGE_SAMPLED_BIT

```fun
pub const u32 VK_IMAGE_USAGE_SAMPLED_BIT = 0x00000004;
```

## VK_IMAGE_USAGE_STORAGE_BIT

```fun
pub const u32 VK_IMAGE_USAGE_STORAGE_BIT = 0x00000008;
```

## VK_IMAGE_TYPE_2D

```fun
pub const u32 VK_IMAGE_TYPE_2D  = 1;
```

## VK_IMAGE_TYPE_3D

```fun
pub const u32 VK_IMAGE_TYPE_3D  = 2;
```

## VK_IMAGE_TILING_OPTIMAL

```fun
pub const u32 VK_IMAGE_TILING_OPTIMAL = 0;
```

## VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL

```fun
pub const u32 VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL = 5;
```

## VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL

```fun
pub const u32 VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL = 7;
```

## VK_ACCESS_SHADER_READ_BIT

```fun
pub const u32 VK_ACCESS_SHADER_READ_BIT = 0x00000020;
```

## VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT = 0x00000080;
```

## VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT

```fun
pub const u32 VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT = 0x00000001;
```

## VK_FILTER_NEAREST

```fun
pub const u32 VK_FILTER_NEAREST = 0;
```

## VK_FILTER_LINEAR

```fun
pub const u32 VK_FILTER_LINEAR  = 1;
```

## VK_SAMPLER_MIPMAP_MODE_NEAREST

```fun
pub const u32 VK_SAMPLER_MIPMAP_MODE_NEAREST = 0;
```

## VK_SAMPLER_MIPMAP_MODE_LINEAR

```fun
pub const u32 VK_SAMPLER_MIPMAP_MODE_LINEAR = 1;
```

## VK_SAMPLER_ADDRESS_MODE_REPEAT

```fun
pub const u32 VK_SAMPLER_ADDRESS_MODE_REPEAT = 0;
```

## VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE

```fun
pub const u32 VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE = 2;
```

## VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER

```fun
pub const u32 VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER = 1;
```

## VK_DESCRIPTOR_POOL_CREATE_FREE_DESCRIPTOR_SET_BIT

```fun
pub const u32 VK_DESCRIPTOR_POOL_CREATE_FREE_DESCRIPTOR_SET_BIT = 0x00000001;
```

## VK_INSTANCE_CREATE_ENUMERATE_PORTABILITY_BIT_KHR

```fun
pub const u32 VK_INSTANCE_CREATE_ENUMERATE_PORTABILITY_BIT_KHR = 0x00000001;
```

## VK_QUEUE_GRAPHICS_BIT

```fun
pub const u32 VK_QUEUE_GRAPHICS_BIT = 0x00000001;
```

## VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU

```fun
pub const u32 VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU = 1;
```

## VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU

```fun
pub const u32 VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU = 2;
```

## VK_FORMAT_R8G8B8A8_UNORM

```fun
pub const u32 VK_FORMAT_R8G8B8A8_UNORM = 37;
```

## VK_FORMAT_R8G8B8A8_SRGB

```fun
pub const u32 VK_FORMAT_R8G8B8A8_SRGB = 43;
```

## VK_FORMAT_BC7_UNORM_BLOCK

```fun
pub const u32 VK_FORMAT_BC7_UNORM_BLOCK = 145;
```

## VK_FORMAT_BC7_SRGB_BLOCK

```fun
pub const u32 VK_FORMAT_BC7_SRGB_BLOCK = 146;
```

## VK_FORMAT_B8G8R8A8_UNORM

```fun
pub const u32 VK_FORMAT_B8G8R8A8_UNORM = 44;
```

## VK_FORMAT_B8G8R8A8_SRGB

```fun
pub const u32 VK_FORMAT_B8G8R8A8_SRGB = 50;
```

## VK_COLOR_SPACE_SRGB_NONLINEAR_KHR

```fun
pub const u32 VK_COLOR_SPACE_SRGB_NONLINEAR_KHR = 0;
```

## VK_PRESENT_MODE_IMMEDIATE_KHR

```fun
pub const u32 VK_PRESENT_MODE_IMMEDIATE_KHR = 0;
```

## VK_PRESENT_MODE_MAILBOX_KHR

```fun
pub const u32 VK_PRESENT_MODE_MAILBOX_KHR = 1;
```

## VK_PRESENT_MODE_FIFO_KHR

```fun
pub const u32 VK_PRESENT_MODE_FIFO_KHR = 2;
```

## VK_IMAGE_USAGE_TRANSFER_SRC_BIT

```fun
pub const u32 VK_IMAGE_USAGE_TRANSFER_SRC_BIT = 0x00000001;
```

## VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT

```fun
pub const u32 VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT = 0x00000010;
```

## VK_BUFFER_USAGE_TRANSFER_DST_BIT

```fun
pub const u32 VK_BUFFER_USAGE_TRANSFER_DST_BIT = 0x00000002;
```

## VK_SHARING_MODE_EXCLUSIVE

```fun
pub const u32 VK_SHARING_MODE_EXCLUSIVE = 0;
```

## VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR

```fun
pub const u32 VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR = 0x00000001;
```

## VK_IMAGE_VIEW_TYPE_2D

```fun
pub const u32 VK_IMAGE_VIEW_TYPE_2D = 1;
```

## VK_IMAGE_VIEW_TYPE_3D

```fun
pub const u32 VK_IMAGE_VIEW_TYPE_3D = 2;
```

## VK_IMAGE_VIEW_TYPE_2D_ARRAY

```fun
pub const u32 VK_IMAGE_VIEW_TYPE_2D_ARRAY = 5;
```

## VK_IMAGE_ASPECT_COLOR_BIT

```fun
pub const u32 VK_IMAGE_ASPECT_COLOR_BIT = 0x00000001;
```

## VK_IMAGE_LAYOUT_UNDEFINED

```fun
pub const u32 VK_IMAGE_LAYOUT_UNDEFINED = 0;
```

## VK_IMAGE_LAYOUT_GENERAL

```fun
pub const u32 VK_IMAGE_LAYOUT_GENERAL = 1;
```

## VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL

```fun
pub const u32 VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL = 2;
```

## VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL

```fun
pub const u32 VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL = 6;
```

## VK_IMAGE_LAYOUT_PRESENT_SRC_KHR

```fun
pub const u32 VK_IMAGE_LAYOUT_PRESENT_SRC_KHR = 1000001002;
```

## VK_ACCESS_TRANSFER_READ_BIT

```fun
pub const u32 VK_ACCESS_TRANSFER_READ_BIT = 0x00000800;
```

## VK_ACCESS_COLOR_ATTACHMENT_READ_BIT

```fun
pub const u32 VK_ACCESS_COLOR_ATTACHMENT_READ_BIT = 0x00000080;
```

## VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT

```fun
pub const u32 VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT = 0x00000100;
```

## VK_ACCESS_HOST_READ_BIT

```fun
pub const u32 VK_ACCESS_HOST_READ_BIT = 0x00002000;
```

## VK_ACCESS_TRANSFER_WRITE_BIT

```fun
pub const u32 VK_ACCESS_TRANSFER_WRITE_BIT = 0x00001000;
```

## VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT = 0x00000001;
```

## VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT = 0x00000400;
```

## VK_PIPELINE_STAGE_TRANSFER_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_TRANSFER_BIT = 0x00001000;
```

## VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT = 0x00002000;
```

## VK_PIPELINE_STAGE_ALL_COMMANDS_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_ALL_COMMANDS_BIT = 0x00010000;
```

## VK_PIPELINE_STAGE_HOST_BIT

```fun
pub const u32 VK_PIPELINE_STAGE_HOST_BIT = 0x00004000;
```

## VK_ATTACHMENT_LOAD_OP_LOAD

```fun
pub const u32 VK_ATTACHMENT_LOAD_OP_LOAD = 0;
```

## VK_ATTACHMENT_LOAD_OP_CLEAR

```fun
pub const u32 VK_ATTACHMENT_LOAD_OP_CLEAR = 1;
```

## VK_ATTACHMENT_STORE_OP_STORE

```fun
pub const u32 VK_ATTACHMENT_STORE_OP_STORE = 0;
```

## VK_RESOLVE_MODE_NONE

```fun
pub const u32 VK_RESOLVE_MODE_NONE = 0;
```

## VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT

```fun
pub const u32 VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT = 0x00000002;
```

## VK_COMMAND_BUFFER_LEVEL_PRIMARY

```fun
pub const u32 VK_COMMAND_BUFFER_LEVEL_PRIMARY = 0;
```

## VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT

```fun
pub const u32 VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT = 0x00000001;
```

## VK_SEMAPHORE_TYPE_TIMELINE

```fun
pub const u32 VK_SEMAPHORE_TYPE_TIMELINE = 1;
```

## VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT

```fun
pub const u32 VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT = 0x00000002;
```

## VK_MEMORY_PROPERTY_HOST_COHERENT_BIT

```fun
pub const u32 VK_MEMORY_PROPERTY_HOST_COHERENT_BIT = 0x00000004;
```

## VK_MEMORY_PROPERTY_HOST_CACHED_BIT

```fun
pub const u32 VK_MEMORY_PROPERTY_HOST_CACHED_BIT = 0x00000008;
```

## vk_version

```fun
pub fun vk_version(u32 major, u32 minor, u32 patch) u32
```

Vulkan versions as `VK_MAKE_API_VERSION` packs them.

## vk_version_major

```fun
pub fun vk_version_major(u32 v) u32
```

## vk_version_minor

```fun
pub fun vk_version_minor(u32 v) u32
```

## vk_version_patch

```fun
pub fun vk_version_patch(u32 v) u32
```

## VkExtent2D

```fun
pub compound VkExtent2D {
  u32 width;
  u32 height;
}
```

## VkExtent3D

```fun
pub compound VkExtent3D {
  u32 width;
  u32 height;
  u32 depth;
}
```

## VkOffset2D

```fun
pub compound VkOffset2D {
  i32 x;
  i32 y;
}
```

## VkOffset3D

```fun
pub compound VkOffset3D {
  i32 x;
  i32 y;
  i32 z;
}
```

## VkRect2D

```fun
pub compound VkRect2D {
  VkOffset2D offset;
  VkExtent2D extent;
}
```

## VkClearAttachment

```fun
pub compound VkClearAttachment {
  u32    aspectMask;
  u32    colorAttachment;
  f32[4] clearValue;
}
```

What `CmdClearAttachments` clears: an aspect of an attachment of the
pass being recorded, to a color or, as depth then stencil, a depth.

## VkClearRect

```fun
pub compound VkClearRect {
  VkRect2D rect;
  u32      baseArrayLayer;
  u32      layerCount;
}
```

## VkApplicationInfo

```fun
pub compound VkApplicationInfo {
  u32  sType;
  raw* pNext;
  str  pApplicationName;
  u32  applicationVersion;
  str  pEngineName;
  u32  engineVersion;
  u32  apiVersion;
}
```

## VkInstanceCreateInfo

```fun
pub compound VkInstanceCreateInfo {
  u32                sType;
  raw*               pNext;
  u32                flags;
  VkApplicationInfo* pApplicationInfo;
  u32                enabledLayerCount;
  str*               ppEnabledLayerNames;
  u32                enabledExtensionCount;
  str*               ppEnabledExtensionNames;
}
```

## VkExtensionProperties

```fun
pub compound VkExtensionProperties {
  u8[256] extensionName;
  u32     specVersion;
}
```

## VkPhysicalDeviceProperties

```fun
pub compound VkPhysicalDeviceProperties {
  u32      apiVersion;
  u32      driverVersion;
  u32      vendorID;
  u32      deviceID;
  u32      deviceType;
  u8[256]  deviceName;
  u8[16]   pipelineCacheUUID;
  u64[128] rest;
}
```

The leading fields of VkPhysicalDeviceProperties. `rest` covers the
device limits and sparse properties Whirlwind doesn't read yet, so the
driver has the whole structure's room to write into.

## VkQueueFamilyProperties

```fun
pub compound VkQueueFamilyProperties {
  u32        queueFlags;
  u32        queueCount;
  u32        timestampValidBits;
  VkExtent3D minImageTransferGranularity;
}
```

## VkMemoryType

```fun
pub compound VkMemoryType {
  u32 propertyFlags;
  u32 heapIndex;
}
```

## VK_MEMORY_HEAP_DEVICE_LOCAL_BIT

```fun
pub const u32 VK_MEMORY_HEAP_DEVICE_LOCAL_BIT = 1;
```

## VkMemoryHeap

```fun
pub compound VkMemoryHeap {
  u64 size;
  u32 flags;
}
```

## VkPhysicalDeviceMemoryProperties

```fun
pub compound VkPhysicalDeviceMemoryProperties {
  u32              memoryTypeCount;
  VkMemoryType[32] memoryTypes;
  u32              memoryHeapCount;
  VkMemoryHeap[16] memoryHeaps;
}
```

## VkPhysicalDeviceMemoryProperties2

```fun
pub compound VkPhysicalDeviceMemoryProperties2 {
  u32  sType;
  raw* pNext;
  VkPhysicalDeviceMemoryProperties memoryProperties;
}
```

## VkPhysicalDeviceMemoryBudgetPropertiesEXT

```fun
pub compound VkPhysicalDeviceMemoryBudgetPropertiesEXT {
  u32     sType;
  raw*    pNext;
  u64[16] heapBudget;
  u64[16] heapUsage;
}
```

## VkDeviceQueueCreateInfo

```fun
pub compound VkDeviceQueueCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  queueFamilyIndex;
  u32  queueCount;
  f32* pQueuePriorities;
}
```

## VkDeviceCreateInfo

```fun
pub compound VkDeviceCreateInfo {
  u32                      sType;
  raw*                     pNext;
  u32                      flags;
  u32                      queueCreateInfoCount;
  VkDeviceQueueCreateInfo* pQueueCreateInfos;
  u32                      enabledLayerCount;
  str*                     ppEnabledLayerNames;
  u32                      enabledExtensionCount;
  str*                     ppEnabledExtensionNames;
  raw*                     pEnabledFeatures;
}
```

## VkPhysicalDeviceDynamicRenderingFeatures

```fun
pub compound VkPhysicalDeviceDynamicRenderingFeatures {
  u32  sType;
  raw* pNext;
  u32  dynamicRendering;
}
```

## VkPhysicalDeviceFeatures2

```fun
pub compound VkPhysicalDeviceFeatures2 {
  u32     sType;
  raw*    pNext;
  u32[55] features;
}
```

The core features, their 55 flags in the order Vulkan declares them.

## VkPhysicalDeviceVulkan12Features

```fun
pub compound VkPhysicalDeviceVulkan12Features {
  u32     sType;
  raw*    pNext;
  u32[47] features;
}
```

Vulkan 1.2's features, its 47 flags in the order Vulkan declares them.

## VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR

```fun
pub compound VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR {
  u32  sType;
  raw* pNext;
  u32  fragmentShaderBarycentric;
}
```

## VkPhysicalDeviceRayQueryFeaturesKHR

```fun
pub compound VkPhysicalDeviceRayQueryFeaturesKHR {
  u32  sType;
  raw* pNext;
  u32  rayQuery;
}
```

## VkPhysicalDeviceAccelerationStructureFeaturesKHR

```fun
pub compound VkPhysicalDeviceAccelerationStructureFeaturesKHR {
  u32  sType;
  raw* pNext;
  u32  accelerationStructure;
  u32  accelerationStructureCaptureReplay;
  u32  accelerationStructureIndirectBuild;
  u32  accelerationStructureHostCommands;
  u32  descriptorBindingAccelerationStructureUpdateAfterBind;
}
```

## VkPhysicalDeviceMeshShaderFeaturesEXT

```fun
pub compound VkPhysicalDeviceMeshShaderFeaturesEXT {
  u32  sType;
  raw* pNext;
  u32  taskShader;
  u32  meshShader;
  u32  multiviewMeshShader;
  u32  primitiveFragmentShadingRateMeshShader;
  u32  meshShaderQueries;
}
```

## VkPhysicalDeviceSubgroupSizeControlFeatures

```fun
pub compound VkPhysicalDeviceSubgroupSizeControlFeatures {
  u32  sType;
  raw* pNext;
  u32  subgroupSizeControl;
  u32  computeFullSubgroups;
}
```

## VkPhysicalDeviceProperties2

```fun
pub compound VkPhysicalDeviceProperties2 {
  u32                        sType;
  raw*                       pNext;
  VkPhysicalDeviceProperties properties;
}
```

## VkPhysicalDeviceMeshShaderPropertiesEXT

```fun
pub compound VkPhysicalDeviceMeshShaderPropertiesEXT {
  u32    sType;
  raw*   pNext;
  u32    maxTaskWorkGroupTotalCount;
  u32[3] maxTaskWorkGroupCount;
  u32    maxTaskWorkGroupInvocations;
  u32[3] maxTaskWorkGroupSize;
  u32    maxTaskPayloadSize;
  u32    maxTaskSharedMemorySize;
  u32    maxTaskPayloadAndSharedMemorySize;
  u32    maxMeshWorkGroupTotalCount;
  u32[3] maxMeshWorkGroupCount;
  u32    maxMeshWorkGroupInvocations;
  u32[3] maxMeshWorkGroupSize;
  u32    maxMeshSharedMemorySize;
  u32    maxMeshPayloadAndSharedMemorySize;
  u32    maxMeshOutputMemorySize;
  u32    maxMeshPayloadAndOutputMemorySize;
  u32    maxMeshOutputComponents;
  u32    maxMeshOutputVertices;
  u32    maxMeshOutputPrimitives;
  u32    maxMeshOutputLayers;
  u32    maxMeshMultiviewViewCount;
  u32    meshOutputPerVertexGranularity;
  u32    meshOutputPerPrimitiveGranularity;
  u32    maxPreferredTaskWorkGroupInvocations;
  u32    maxPreferredMeshWorkGroupInvocations;
  u32    prefersLocalInvocationVertexOutput;
  u32    prefersLocalInvocationPrimitiveOutput;
  u32    prefersCompactVertexOutput;
  u32    prefersCompactPrimitiveOutput;
}
```

## VkSurfaceCapabilitiesKHR

```fun
pub compound VkSurfaceCapabilitiesKHR {
  u32        minImageCount;
  u32        maxImageCount;
  VkExtent2D currentExtent;
  VkExtent2D minImageExtent;
  VkExtent2D maxImageExtent;
  u32        maxImageArrayLayers;
  u32        supportedTransforms;
  u32        currentTransform;
  u32        supportedCompositeAlpha;
  u32        supportedUsageFlags;
}
```

## VkSurfaceFormatKHR

```fun
pub compound VkSurfaceFormatKHR {
  u32 format;
  u32 colorSpace;
}
```

## VkSwapchainCreateInfoKHR

```fun
pub compound VkSwapchainCreateInfoKHR {
  u32        sType;
  raw*       pNext;
  u32        flags;
  u64        surface;
  u32        minImageCount;
  u32        imageFormat;
  u32        imageColorSpace;
  VkExtent2D imageExtent;
  u32        imageArrayLayers;
  u32        imageUsage;
  u32        imageSharingMode;
  u32        queueFamilyIndexCount;
  u32*       pQueueFamilyIndices;
  u32        preTransform;
  u32        compositeAlpha;
  u32        presentMode;
  u32        clipped;
  u64        oldSwapchain;
}
```

## VkComponentMapping

```fun
pub compound VkComponentMapping {
  u32 r;
  u32 g;
  u32 b;
  u32 a;
}
```

## VkImageSubresourceRange

```fun
pub compound VkImageSubresourceRange {
  u32 aspectMask;
  u32 baseMipLevel;
  u32 levelCount;
  u32 baseArrayLayer;
  u32 layerCount;
}
```

## VkImageSubresourceLayers

```fun
pub compound VkImageSubresourceLayers {
  u32 aspectMask;
  u32 mipLevel;
  u32 baseArrayLayer;
  u32 layerCount;
}
```

## VkImageBlit

```fun
pub compound VkImageBlit {
  VkImageSubresourceLayers srcSubresource;
  VkOffset3D[2]            srcOffsets;
  VkImageSubresourceLayers dstSubresource;
  VkOffset3D[2]            dstOffsets;
}
```

A region of one image scaled into another, as two corners each.

## VkImageCopy

```fun
pub compound VkImageCopy {
  VkImageSubresourceLayers srcSubresource;
  VkOffset3D               srcOffset;
  VkImageSubresourceLayers dstSubresource;
  VkOffset3D               dstOffset;
  VkExtent3D               extent;
}
```

## VkImageViewCreateInfo

```fun
pub compound VkImageViewCreateInfo {
  u32                     sType;
  raw*                    pNext;
  u32                     flags;
  u64                     image;
  u32                     viewType;
  u32                     format;
  VkComponentMapping      components;
  VkImageSubresourceRange subresourceRange;
}
```

## VkCommandPoolCreateInfo

```fun
pub compound VkCommandPoolCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  queueFamilyIndex;
}
```

## VkCommandBufferAllocateInfo

```fun
pub compound VkCommandBufferAllocateInfo {
  u32  sType;
  raw* pNext;
  u64  commandPool;
  u32  level;
  u32  commandBufferCount;
}
```

## VkCommandBufferBeginInfo

```fun
pub compound VkCommandBufferBeginInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  raw* pInheritanceInfo;
}
```

## VkSemaphoreCreateInfo

```fun
pub compound VkSemaphoreCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
}
```

## VkSemaphoreTypeCreateInfo

```fun
pub compound VkSemaphoreTypeCreateInfo {
  u32  sType;
  raw* pNext;
  u32  semaphoreType;
  u64  initialValue;
}
```

## VkTimelineSemaphoreSubmitInfo

```fun
pub compound VkTimelineSemaphoreSubmitInfo {
  u32  sType;
  raw* pNext;
  u32  waitSemaphoreValueCount;
  u64* pWaitSemaphoreValues;
  u32  signalSemaphoreValueCount;
  u64* pSignalSemaphoreValues;
}
```

The values to wait for and signal on the timeline semaphores of a
submit, one per semaphore; a binary semaphore's value is ignored.

## VkSemaphoreWaitInfo

```fun
pub compound VkSemaphoreWaitInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  semaphoreCount;
  u64* pSemaphores;
  u64* pValues;
}
```

## VkSubmitInfo

```fun
pub compound VkSubmitInfo {
  u32   sType;
  raw*  pNext;
  u32   waitSemaphoreCount;
  u64*  pWaitSemaphores;
  u32*  pWaitDstStageMask;
  u32   commandBufferCount;
  raw** pCommandBuffers;
  u32   signalSemaphoreCount;
  u64*  pSignalSemaphores;
}
```

## VkPresentInfoKHR

```fun
pub compound VkPresentInfoKHR {
  u32  sType;
  raw* pNext;
  u32  waitSemaphoreCount;
  u64* pWaitSemaphores;
  u32  swapchainCount;
  u64* pSwapchains;
  u32* pImageIndices;
  i32* pResults;
}
```

## VkImageMemoryBarrier

```fun
pub compound VkImageMemoryBarrier {
  u32                     sType;
  raw*                    pNext;
  u32                     srcAccessMask;
  u32                     dstAccessMask;
  u32                     oldLayout;
  u32                     newLayout;
  u32                     srcQueueFamilyIndex;
  u32                     dstQueueFamilyIndex;
  u64                     image;
  VkImageSubresourceRange subresourceRange;
}
```

## VkRenderingAttachmentInfo

```fun
pub compound VkRenderingAttachmentInfo {
  u32    sType;
  raw*   pNext;
  u64    imageView;
  u32    imageLayout;
  u32    resolveMode;
  u64    resolveImageView;
  u32    resolveImageLayout;
  u32    loadOp;
  u32    storeOp;
  // VkClearValue, a union; colors are four floats.
  f32[4] clearValue;
}
```

## VkRenderingInfo

```fun
pub compound VkRenderingInfo {
  u32                        sType;
  raw*                       pNext;
  u32                        flags;
  VkRect2D                   renderArea;
  u32                        layerCount;
  u32                        viewMask;
  u32                        colorAttachmentCount;
  VkRenderingAttachmentInfo* pColorAttachments;
  VkRenderingAttachmentInfo* pDepthAttachment;
  raw*                       pStencilAttachment;
}
```

## VkBufferCreateInfo

```fun
pub compound VkBufferCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u64  size;
  u32  usage;
  u32  sharingMode;
  u32  queueFamilyIndexCount;
  u32* pQueueFamilyIndices;
}
```

## VkMemoryRequirements

```fun
pub compound VkMemoryRequirements {
  u64 size;
  u64 alignment;
  u32 memoryTypeBits;
}
```

## VkMemoryAllocateInfo

```fun
pub compound VkMemoryAllocateInfo {
  u32  sType;
  raw* pNext;
  u64  allocationSize;
  u32  memoryTypeIndex;
}
```

## VkBufferImageCopy

```fun
pub compound VkBufferImageCopy {
  u64                      bufferOffset;
  u32                      bufferRowLength;
  u32                      bufferImageHeight;
  VkImageSubresourceLayers imageSubresource;
  VkOffset3D               imageOffset;
  VkExtent3D               imageExtent;
}
```

## VkViewport

```fun
pub compound VkViewport {
  f32 x;
  f32 y;
  f32 width;
  f32 height;
  f32 minDepth;
  f32 maxDepth;
}
```

## VkShaderModuleCreateInfo

```fun
pub compound VkShaderModuleCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u64  codeSize;
  u32* pCode;
}
```

## VkPushConstantRange

```fun
pub compound VkPushConstantRange {
  u32 stageFlags;
  u32 offset;
  u32 size;
}
```

## VkPipelineLayoutCreateInfo

```fun
pub compound VkPipelineLayoutCreateInfo {
  u32                  sType;
  raw*                 pNext;
  u32                  flags;
  u32                  setLayoutCount;
  u64*                 pSetLayouts;
  u32                  pushConstantRangeCount;
  VkPushConstantRange* pPushConstantRanges;
}
```

## VkPipelineShaderStageCreateInfo

```fun
pub compound VkPipelineShaderStageCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  stage;
  u64  module;
  str  pName;
  raw* pSpecializationInfo;
}
```

## VkSpecializationMapEntry

```fun
pub compound VkSpecializationMapEntry {
  u32 constantID;
  u32 offset;
  u64 size;
}
```

## VkSpecializationInfo

```fun
pub compound VkSpecializationInfo {
  u32                       mapEntryCount;
  VkSpecializationMapEntry* pMapEntries;
  u64                       dataSize;
  raw*                      pData;
}
```

## VK_STRUCTURE_TYPE_PIPELINE_CACHE_CREATE_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_PIPELINE_CACHE_CREATE_INFO = 17;
```

A pipeline cache, primed with what an earlier run kept, so pipelines
built before are built again without compiling their shaders.

## VkPipelineCacheCreateInfo

```fun
pub compound VkPipelineCacheCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u64  initialDataSize;
  raw* pInitialData;
}
```

## VkComputePipelineCreateInfo

```fun
pub compound VkComputePipelineCreateInfo {
  u32                             sType;
  raw*                            pNext;
  u32                             flags;
  VkPipelineShaderStageCreateInfo stage;
  u64                             layout;
  u64                             basePipelineHandle;
  i32                             basePipelineIndex;
}
```

## VkBufferMemoryBarrier

```fun
pub compound VkBufferMemoryBarrier {
  u32  sType;
  raw* pNext;
  u32  srcAccessMask;
  u32  dstAccessMask;
  u32  srcQueueFamilyIndex;
  u32  dstQueueFamilyIndex;
  u64  buffer;
  u64  offset;
  u64  size;
}
```

## VkDescriptorBufferInfo

```fun
pub compound VkDescriptorBufferInfo {
  u64 buffer;
  u64 offset;
  u64 range;
}
```

## VkBufferCopy

```fun
pub compound VkBufferCopy {
  u64 srcOffset;
  u64 dstOffset;
  u64 size;
}
```

## VkVertexInputBindingDescription

```fun
pub compound VkVertexInputBindingDescription {
  u32 binding;
  u32 stride;
  u32 inputRate;
}
```

## VkVertexInputAttributeDescription

```fun
pub compound VkVertexInputAttributeDescription {
  u32 location;
  u32 binding;
  u32 format;
  u32 offset;
}
```

## VkPipelineVertexInputStateCreateInfo

```fun
pub compound VkPipelineVertexInputStateCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  vertexBindingDescriptionCount;
  VkVertexInputBindingDescription* pVertexBindingDescriptions;
  u32  vertexAttributeDescriptionCount;
  VkVertexInputAttributeDescription* pVertexAttributeDescriptions;
}
```

## VkPipelineInputAssemblyStateCreateInfo

```fun
pub compound VkPipelineInputAssemblyStateCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  topology;
  u32  primitiveRestartEnable;
}
```

## VkPipelineViewportStateCreateInfo

```fun
pub compound VkPipelineViewportStateCreateInfo {
  u32         sType;
  raw*        pNext;
  u32         flags;
  u32         viewportCount;
  VkViewport* pViewports;
  u32         scissorCount;
  VkRect2D*   pScissors;
}
```

## VkPipelineRasterizationStateCreateInfo

```fun
pub compound VkPipelineRasterizationStateCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  depthClampEnable;
  u32  rasterizerDiscardEnable;
  u32  polygonMode;
  u32  cullMode;
  u32  frontFace;
  u32  depthBiasEnable;
  f32  depthBiasConstantFactor;
  f32  depthBiasClamp;
  f32  depthBiasSlopeFactor;
  f32  lineWidth;
}
```

## VkPipelineMultisampleStateCreateInfo

```fun
pub compound VkPipelineMultisampleStateCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  rasterizationSamples;
  u32  sampleShadingEnable;
  f32  minSampleShading;
  u32* pSampleMask;
  u32  alphaToCoverageEnable;
  u32  alphaToOneEnable;
}
```

## VkPipelineColorBlendAttachmentState

```fun
pub compound VkPipelineColorBlendAttachmentState {
  u32 blendEnable;
  u32 srcColorBlendFactor;
  u32 dstColorBlendFactor;
  u32 colorBlendOp;
  u32 srcAlphaBlendFactor;
  u32 dstAlphaBlendFactor;
  u32 alphaBlendOp;
  u32 colorWriteMask;
}
```

## VkPipelineColorBlendStateCreateInfo

```fun
pub compound VkPipelineColorBlendStateCreateInfo {
  u32    sType;
  raw*   pNext;
  u32    flags;
  u32    logicOpEnable;
  u32    logicOp;
  u32    attachmentCount;
  VkPipelineColorBlendAttachmentState* pAttachments;
  f32[4] blendConstants;
}
```

## VkPipelineDynamicStateCreateInfo

```fun
pub compound VkPipelineDynamicStateCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  dynamicStateCount;
  u32* pDynamicStates;
}
```

## VkPipelineDepthStencilStateCreateInfo

```fun
pub compound VkPipelineDepthStencilStateCreateInfo {
  u32    sType;
  raw*   pNext;
  u32    flags;
  u32    depthTestEnable;
  u32    depthWriteEnable;
  u32    depthCompareOp;
  u32    depthBoundsTestEnable;
  u32    stencilTestEnable;
  // Two VkStencilOpStates, seven u32s each; stencil stays off.
  u32[7] front;
  u32[7] back;
  f32    minDepthBounds;
  f32    maxDepthBounds;
}
```

## VkPipelineRenderingCreateInfo

```fun
pub compound VkPipelineRenderingCreateInfo {
  u32  sType;
  raw* pNext;
  u32  viewMask;
  u32  colorAttachmentCount;
  u32* pColorAttachmentFormats;
  u32  depthAttachmentFormat;
  u32  stencilAttachmentFormat;
}
```

## VkGraphicsPipelineCreateInfo

```fun
pub compound VkGraphicsPipelineCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  stageCount;
  VkPipelineShaderStageCreateInfo* pStages;
  VkPipelineVertexInputStateCreateInfo* pVertexInputState;
  VkPipelineInputAssemblyStateCreateInfo* pInputAssemblyState;
  raw* pTessellationState;
  VkPipelineViewportStateCreateInfo* pViewportState;
  VkPipelineRasterizationStateCreateInfo* pRasterizationState;
  VkPipelineMultisampleStateCreateInfo* pMultisampleState;
  raw* pDepthStencilState;
  VkPipelineColorBlendStateCreateInfo* pColorBlendState;
  VkPipelineDynamicStateCreateInfo* pDynamicState;
  u64  layout;
  u64  renderPass;
  u32  subpass;
  u64  basePipelineHandle;
  i32  basePipelineIndex;
}
```

## VkImageCreateInfo

```fun
pub compound VkImageCreateInfo {
  u32        sType;
  raw*       pNext;
  u32        flags;
  u32        imageType;
  u32        format;
  VkExtent3D extent;
  u32        mipLevels;
  u32        arrayLayers;
  u32        samples;
  u32        tiling;
  u32        usage;
  u32        sharingMode;
  u32        queueFamilyIndexCount;
  u32*       pQueueFamilyIndices;
  u32        initialLayout;
}
```

## VkSamplerCreateInfo

```fun
pub compound VkSamplerCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  magFilter;
  u32  minFilter;
  u32  mipmapMode;
  u32  addressModeU;
  u32  addressModeV;
  u32  addressModeW;
  f32  mipLodBias;
  u32  anisotropyEnable;
  f32  maxAnisotropy;
  u32  compareEnable;
  u32  compareOp;
  f32  minLod;
  f32  maxLod;
  u32  borderColor;
  u32  unnormalizedCoordinates;
}
```

## VkDescriptorSetLayoutBinding

```fun
pub compound VkDescriptorSetLayoutBinding {
  u32  binding;
  u32  descriptorType;
  u32  descriptorCount;
  u32  stageFlags;
  u64* pImmutableSamplers;
}
```

## VkDescriptorSetLayoutCreateInfo

```fun
pub compound VkDescriptorSetLayoutCreateInfo {
  u32                           sType;
  raw*                          pNext;
  u32                           flags;
  u32                           bindingCount;
  VkDescriptorSetLayoutBinding* pBindings;
}
```

## VkDescriptorPoolSize

```fun
pub compound VkDescriptorPoolSize {
  u32 kind;
  u32 descriptorCount;
}
```

## VkMemoryBarrier

```fun
pub compound VkMemoryBarrier {
  u32  sType;
  raw* pNext;
  u32  srcAccessMask;
  u32  dstAccessMask;
}
```

A barrier on all memory, as `CmdPipelineBarrier` takes in its memory
barriers.

## VkQueryPoolCreateInfo

```fun
pub compound VkQueryPoolCreateInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  queryType;
  u32  queryCount;
  u32  pipelineStatistics;
}
```

## VkDescriptorPoolCreateInfo

```fun
pub compound VkDescriptorPoolCreateInfo {
  u32                   sType;
  raw*                  pNext;
  u32                   flags;
  u32                   maxSets;
  u32                   poolSizeCount;
  VkDescriptorPoolSize* pPoolSizes;
}
```

## VkDescriptorSetAllocateInfo

```fun
pub compound VkDescriptorSetAllocateInfo {
  u32  sType;
  raw* pNext;
  u64  descriptorPool;
  u32  descriptorSetCount;
  u64* pSetLayouts;
}
```

## VkDescriptorImageInfo

```fun
pub compound VkDescriptorImageInfo {
  u64 sampler;
  u64 imageView;
  u32 imageLayout;
}
```

## VkWriteDescriptorSet

```fun
pub compound VkWriteDescriptorSet {
  u32                     sType;
  raw*                    pNext;
  u64                     dstSet;
  u32                     dstBinding;
  u32                     dstArrayElement;
  u32                     descriptorCount;
  u32                     descriptorType;
  VkDescriptorImageInfo*  pImageInfo;
  VkDescriptorBufferInfo* pBufferInfo;
  raw*                    pTexelBufferView;
}
```

## VK12_FEATURE_BUFFER_DEVICE_ADDRESS

```fun
pub const num VK12_FEATURE_BUFFER_DEVICE_ADDRESS = 38;
```

Ray queries and the acceleration structures they trace, from
VK_KHR_acceleration_structure and VK_KHR_ray_query, and the buffer device
addresses their builds read from.

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_GEOMETRY_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_GEOMETRY_INFO_KHR = 1000150000;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_DEVICE_ADDRESS_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_DEVICE_ADDRESS_INFO_KHR = 1000150002;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_INSTANCES_DATA_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_INSTANCES_DATA_KHR = 1000150004;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_TRIANGLES_DATA_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_TRIANGLES_DATA_KHR = 1000150005;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_GEOMETRY_KHR = 1000150006;
```

## VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET_ACCELERATION_STRUCTURE_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET_ACCELERATION_STRUCTURE_KHR = 1000150007;
```

## VK_STRUCTURE_TYPE_COPY_ACCELERATION_STRUCTURE_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_COPY_ACCELERATION_STRUCTURE_INFO_KHR = 1000150010;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_CREATE_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_CREATE_INFO_KHR = 1000150017;
```

## VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_SIZES_INFO_KHR

```fun
pub const u32 VK_STRUCTURE_TYPE_ACCELERATION_STRUCTURE_BUILD_SIZES_INFO_KHR = 1000150020;
```

## VK_STRUCTURE_TYPE_BUFFER_DEVICE_ADDRESS_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_BUFFER_DEVICE_ADDRESS_INFO = 1000244001;
```

## VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_FLAGS_INFO

```fun
pub const u32 VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_FLAGS_INFO = 1000060000;
```

## VK_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL_KHR

```fun
pub const u32 VK_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL_KHR = 0;
```

## VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR

```fun
pub const u32 VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR = 1;
```

## VK_ACCELERATION_STRUCTURE_BUILD_TYPE_DEVICE_KHR

```fun
pub const u32 VK_ACCELERATION_STRUCTURE_BUILD_TYPE_DEVICE_KHR = 1;
```

## VK_GEOMETRY_TYPE_TRIANGLES_KHR

```fun
pub const u32 VK_GEOMETRY_TYPE_TRIANGLES_KHR = 0;
```

## VK_GEOMETRY_TYPE_INSTANCES_KHR

```fun
pub const u32 VK_GEOMETRY_TYPE_INSTANCES_KHR = 2;
```

## VK_GEOMETRY_OPAQUE_BIT_KHR

```fun
pub const u32 VK_GEOMETRY_OPAQUE_BIT_KHR = 0x00000001;
```

## VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_UPDATE_BIT_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_UPDATE_BIT_KHR = 0x00000001;
```

## VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_COMPACTION_BIT_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_COMPACTION_BIT_KHR = 0x00000002;
```

## VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_TRACE_BIT_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_TRACE_BIT_KHR = 0x00000004;
```

## VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_BUILD_BIT_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_BUILD_BIT_KHR = 0x00000008;
```

## VK_BUILD_ACCELERATION_STRUCTURE_MODE_BUILD_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_MODE_BUILD_KHR = 0;
```

## VK_BUILD_ACCELERATION_STRUCTURE_MODE_UPDATE_KHR

```fun
pub const u32 VK_BUILD_ACCELERATION_STRUCTURE_MODE_UPDATE_KHR = 1;
```

## VK_COPY_ACCELERATION_STRUCTURE_MODE_COMPACT_KHR

```fun
pub const u32 VK_COPY_ACCELERATION_STRUCTURE_MODE_COMPACT_KHR = 1;
```

## VK_QUERY_TYPE_ACCELERATION_STRUCTURE_COMPACTED_SIZE_KHR

```fun
pub const u32 VK_QUERY_TYPE_ACCELERATION_STRUCTURE_COMPACTED_SIZE_KHR = 1000150000;
```

## VK_GEOMETRY_INSTANCE_TRIANGLE_FACING_CULL_DISABLE_BIT_KHR

```fun
pub const u32 VK_GEOMETRY_INSTANCE_TRIANGLE_FACING_CULL_DISABLE_BIT_KHR = 0x00000001;
```

## VK_GEOMETRY_INSTANCE_FORCE_OPAQUE_BIT_KHR

```fun
pub const u32 VK_GEOMETRY_INSTANCE_FORCE_OPAQUE_BIT_KHR = 0x00000004;
```

## VK_GEOMETRY_INSTANCE_FORCE_NO_OPAQUE_BIT_KHR

```fun
pub const u32 VK_GEOMETRY_INSTANCE_FORCE_NO_OPAQUE_BIT_KHR = 0x00000008;
```

## VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT

```fun
pub const u32 VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT = 0x00020000;
```

## VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_BUILD_INPUT_READ_ONLY_BIT_KHR

```fun
pub const u32 VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_BUILD_INPUT_READ_ONLY_BIT_KHR = 0x00080000;
```

## VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_STORAGE_BIT_KHR

```fun
pub const u32 VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_STORAGE_BIT_KHR = 0x00100000;
```

## VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT

```fun
pub const u32 VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT = 0x00000002;
```

## VK_DESCRIPTOR_TYPE_ACCELERATION_STRUCTURE_KHR

```fun
pub const u32 VK_DESCRIPTOR_TYPE_ACCELERATION_STRUCTURE_KHR = 1000150000;
```

## VK_ACCESS_ACCELERATION_STRUCTURE_READ_BIT_KHR

```fun
pub const u32 VK_ACCESS_ACCELERATION_STRUCTURE_READ_BIT_KHR = 0x00200000;
```

## VK_ACCESS_ACCELERATION_STRUCTURE_WRITE_BIT_KHR

```fun
pub const u32 VK_ACCESS_ACCELERATION_STRUCTURE_WRITE_BIT_KHR = 0x00400000;
```

## VK_PIPELINE_STAGE_ACCELERATION_STRUCTURE_BUILD_BIT_KHR

```fun
pub const u32 VK_PIPELINE_STAGE_ACCELERATION_STRUCTURE_BUILD_BIT_KHR = 0x02000000;
```

## VK_SHADER_STAGE_MESH_BIT_EXT

```fun
pub const u32 VK_SHADER_STAGE_MESH_BIT_EXT = 0x00000080;
```

Mesh shaders, from VK_EXT_mesh_shader.

## VK_PIPELINE_STAGE_MESH_SHADER_BIT_EXT

```fun
pub const u32 VK_PIPELINE_STAGE_MESH_SHADER_BIT_EXT = 0x00100000;
```

## VK_ACCELERATION_STRUCTURE_SCRATCH_ALIGNMENT

```fun
pub const u64 VK_ACCELERATION_STRUCTURE_SCRATCH_ALIGNMENT = 256;
```

Every scratch address a build is given is aligned to this, the most any
device may ask for.

## VkMemoryAllocateFlagsInfo

```fun
pub compound VkMemoryAllocateFlagsInfo {
  u32  sType;
  raw* pNext;
  u32  flags;
  u32  deviceMask;
}
```

## VkBufferDeviceAddressInfo

```fun
pub compound VkBufferDeviceAddressInfo {
  u32  sType;
  raw* pNext;
  u64  buffer;
}
```

## VkAccelerationStructureGeometryTrianglesDataKHR

```fun
pub compound VkAccelerationStructureGeometryTrianglesDataKHR {
  u32  sType;
  raw* pNext;
  u32  vertexFormat;
  u64  vertexData;
  u64  vertexStride;
  u32  maxVertex;
  u32  indexType;
  u64  indexData;
  u64  transformData;
}
```

A triangle geometry's vertices and indices, by device address.

## VkAccelerationStructureGeometryInstancesDataKHR

```fun
pub compound VkAccelerationStructureGeometryInstancesDataKHR {
  u32  sType;
  raw* pNext;
  u32  arrayOfPointers;
  u64  data;
}
```

A top level's instances, by device address. It shares its place in
`VkAccelerationStructureGeometryKHR` with the triangles' data, which
Vulkan declares as a union; this is its first 32 bytes.

## VkAccelerationStructureGeometryKHR

```fun
pub compound VkAccelerationStructureGeometryKHR {
  u32  sType;
  raw* pNext;
  u32  geometryType;
  VkAccelerationStructureGeometryTrianglesDataKHR geometry;
  u32  flags;
}
```

## VkAccelerationStructureBuildGeometryInfoKHR

```fun
pub compound VkAccelerationStructureBuildGeometryInfoKHR {
  u32  sType;
  raw* pNext;
  u32  type;
  u32  flags;
  u32  mode;
  u64  srcAccelerationStructure;
  u64  dstAccelerationStructure;
  u32  geometryCount;
  VkAccelerationStructureGeometryKHR* pGeometries;
  raw* ppGeometries;
  u64  scratchData;
}
```

## VkAccelerationStructureBuildRangeInfoKHR

```fun
pub compound VkAccelerationStructureBuildRangeInfoKHR {
  u32 primitiveCount;
  u32 primitiveOffset;
  u32 firstVertex;
  u32 transformOffset;
}
```

## VkAccelerationStructureBuildSizesInfoKHR

```fun
pub compound VkAccelerationStructureBuildSizesInfoKHR {
  u32  sType;
  raw* pNext;
  u64  accelerationStructureSize;
  u64  updateScratchSize;
  u64  buildScratchSize;
}
```

## VkAccelerationStructureCreateInfoKHR

```fun
pub compound VkAccelerationStructureCreateInfoKHR {
  u32  sType;
  raw* pNext;
  u32  createFlags;
  u64  buffer;
  u64  offset;
  u64  size;
  u32  type;
  u64  deviceAddress;
}
```

## VkAccelerationStructureDeviceAddressInfoKHR

```fun
pub compound VkAccelerationStructureDeviceAddressInfoKHR {
  u32  sType;
  raw* pNext;
  u64  accelerationStructure;
}
```

## VkCopyAccelerationStructureInfoKHR

```fun
pub compound VkCopyAccelerationStructureInfoKHR {
  u32  sType;
  raw* pNext;
  u64  src;
  u64  dst;
  u32  mode;
}
```

## VkWriteDescriptorSetAccelerationStructureKHR

```fun
pub compound VkWriteDescriptorSetAccelerationStructureKHR {
  u32  sType;
  raw* pNext;
  u32  accelerationStructureCount;
  u64* pAccelerationStructures;
}
```

## VkAccelerationStructureInstanceKHR

```fun
pub compound VkAccelerationStructureInstanceKHR {
  f32[12] transform;
  u32     custom_index_mask;
  u32     offset_flags;
  u64     accelerationStructureReference;
}
```

One instance of a top level, as the GPU reads it: a row-major 3 by 4
transform, then the custom index in the low 24 bits with the mask in the
high 8, the hit group offset in the low 24 with the flags in the high 8,
and the bottom level's device address.

## Vk

```fun
pub compound Vk {
  Library                         lib;
  // Loaded only when the device was made with ray queries; see `load_ray`.
  fun(raw*, VkBufferDeviceAddressInfo*) u64 GetBufferDeviceAddress;
  fun(raw*, VkAccelerationStructureCreateInfoKHR*, raw*, u64*) i32 CreateAccelerationStructureKHR;
  fun(raw*, u64, raw*) void       DestroyAccelerationStructureKHR;
  fun(raw*, u32, VkAccelerationStructureBuildGeometryInfoKHR*, u32*, VkAccelerationStructureBuildSizesInfoKHR*) void GetAccelerationStructureBuildSizesKHR;
  fun(raw*, u32, VkAccelerationStructureBuildGeometryInfoKHR*, VkAccelerationStructureBuildRangeInfoKHR**) void CmdBuildAccelerationStructuresKHR;
  fun(raw*, VkAccelerationStructureDeviceAddressInfoKHR*) u64 GetAccelerationStructureDeviceAddressKHR;
  fun(raw*, u32, u64*, u32, u64, u32) void CmdWriteAccelerationStructuresPropertiesKHR;
  fun(raw*, VkCopyAccelerationStructureInfoKHR*) void CmdCopyAccelerationStructureKHR;
  // Loaded only when the device was made with mesh shaders; see
  // `load_mesh`.
  fun(raw*, u64, u64, u32, u32) void CmdDrawMeshTasksIndirectEXT;
  fun(raw*, str) raw*             GetInstanceProcAddr;
  // Global functions, which need no instance.
  fun(u32*) i32                   EnumerateInstanceVersion;
  fun(str, u32*, VkExtensionProperties*) i32 EnumerateInstanceExtensionProperties;
  fun(VkInstanceCreateInfo*, raw*, raw**) i32 CreateInstance;
  // Instance functions.
  fun(raw*, raw*) void            DestroyInstance;
  fun(raw*, u32*, raw**) i32      EnumeratePhysicalDevices;
  fun(raw*, VkPhysicalDeviceProperties*) void GetPhysicalDeviceProperties;
  fun(raw*, u32*, VkQueueFamilyProperties*) void GetPhysicalDeviceQueueFamilyProperties;
  fun(raw*, VkPhysicalDeviceMemoryProperties*) void GetPhysicalDeviceMemoryProperties;
  fun(raw*, str, u32*, VkExtensionProperties*) i32 EnumerateDeviceExtensionProperties;
  fun(raw*, VkDeviceCreateInfo*, raw*, raw**) i32 CreateDevice;
  fun(raw*, str) raw*             GetDeviceProcAddr;
  fun(raw*, u64, raw*) void       DestroySurfaceKHR;
  fun(raw*, u32, u64, u32*) i32   GetPhysicalDeviceSurfaceSupportKHR;
  fun(raw*, u64, VkSurfaceCapabilitiesKHR*) i32 GetPhysicalDeviceSurfaceCapabilitiesKHR;
  fun(raw*, u64, u32*, VkSurfaceFormatKHR*) i32 GetPhysicalDeviceSurfaceFormatsKHR;
  fun(raw*, u64, u32*, u32*) i32  GetPhysicalDeviceSurfacePresentModesKHR;
  fun(raw*, VkPhysicalDeviceFeatures2*) void GetPhysicalDeviceFeatures2;
  fun(raw*, VkPhysicalDeviceProperties2*) void GetPhysicalDeviceProperties2;
  fun(raw*, VkPhysicalDeviceMemoryProperties2*) void GetPhysicalDeviceMemoryProperties2;
  // Device functions.
  fun(raw*, raw*) void            DestroyDevice;
  fun(raw*, u32, u32, raw**) void GetDeviceQueue;
  fun(raw*) i32                   DeviceWaitIdle;
  fun(raw*, VkSwapchainCreateInfoKHR*, raw*, u64*) i32 CreateSwapchainKHR;
  fun(raw*, u64, raw*) void       DestroySwapchainKHR;
  fun(raw*, u64, u32*, u64*) i32  GetSwapchainImagesKHR;
  fun(raw*, u64, u64, u64, u64, u32*) i32 AcquireNextImageKHR;
  fun(raw*, VkPresentInfoKHR*) i32 QueuePresentKHR;
  fun(raw*, VkImageViewCreateInfo*, raw*, u64*) i32 CreateImageView;
  fun(raw*, u64, raw*) void       DestroyImageView;
  fun(raw*, VkCommandPoolCreateInfo*, raw*, u64*) i32 CreateCommandPool;
  fun(raw*, u64, raw*) void       DestroyCommandPool;
  fun(raw*, VkCommandBufferAllocateInfo*, raw**) i32 AllocateCommandBuffers;
  fun(raw*, VkCommandBufferBeginInfo*) i32 BeginCommandBuffer;
  fun(raw*) i32                   EndCommandBuffer;
  fun(raw*, u32) i32              ResetCommandBuffer;
  fun(raw*, VkSemaphoreCreateInfo*, raw*, u64*) i32 CreateSemaphore;
  fun(raw*, u64, raw*) void       DestroySemaphore;
  fun(raw*, VkSemaphoreWaitInfo*, u64) i32 WaitSemaphores;
  fun(raw*, u64, u64*) i32        GetSemaphoreCounterValue;
  fun(raw*, u32, VkSubmitInfo*, u64) i32 QueueSubmit;
  fun(raw*, u32, u32, u32, u32, raw*, u32, raw*, u32, VkImageMemoryBarrier*) void CmdPipelineBarrier;
  fun(raw*, VkRenderingInfo*) void CmdBeginRendering;
  fun(raw*) void                  CmdEndRendering;
  fun(raw*, u64, u32, u64, u32, VkBufferImageCopy*) void CmdCopyImageToBuffer;
  fun(raw*, VkBufferCreateInfo*, raw*, u64*) i32 CreateBuffer;
  fun(raw*, u64, raw*) void       DestroyBuffer;
  fun(raw*, u64, VkMemoryRequirements*) void GetBufferMemoryRequirements;
  fun(raw*, VkMemoryAllocateInfo*, raw*, u64*) i32 AllocateMemory;
  fun(raw*, u64, raw*) void       FreeMemory;
  fun(raw*, u64, u64, u64) i32    BindBufferMemory;
  fun(raw*, u64, u64, u64, u32, raw**) i32 MapMemory;
  fun(raw*, u64) void             UnmapMemory;
  fun(raw*, VkShaderModuleCreateInfo*, raw*, u64*) i32 CreateShaderModule;
  fun(raw*, u64, raw*) void       DestroyShaderModule;
  fun(raw*, VkPipelineLayoutCreateInfo*, raw*, u64*) i32 CreatePipelineLayout;
  fun(raw*, u64, raw*) void       DestroyPipelineLayout;
  fun(raw*, u64, u32, VkGraphicsPipelineCreateInfo*, raw*, u64*) i32 CreateGraphicsPipelines;
  fun(raw*, u64, raw*) void       DestroyPipeline;
  fun(raw*, u32, u64) void        CmdBindPipeline;
  fun(raw*, u32, u32, VkViewport*) void CmdSetViewport;
  fun(raw*, u32, u32, VkRect2D*) void CmdSetScissor;
  fun(raw*, u32, u32, u64*, u64*) void CmdBindVertexBuffers;
  fun(raw*, u64, u64, u32) void   CmdBindIndexBuffer;
  fun(raw*, u64, u32, u32, u32, raw*) void CmdPushConstants;
  fun(raw*, u32, u32, u32, u32) void CmdDraw;
  fun(raw*, u32, u32, u32, i32, u32) void CmdDrawIndexed;
  fun(raw*, u64, u64, u32, u32) void CmdDrawIndirect;
  fun(raw*, u64, u64, u32, u32) void CmdDrawIndexedIndirect;
  fun(raw*, u64, u64) void        CmdDispatchIndirect;
  fun(raw*, VkQueryPoolCreateInfo*, raw*, u64*) i32 CreateQueryPool;
  fun(raw*, u64, raw*) void       DestroyQueryPool;
  fun(raw*, u64, u32, u32) void   CmdResetQueryPool;
  fun(raw*, u32, u64, u32) void   CmdWriteTimestamp;
  fun(raw*, u64, u32, u32, u64, raw*, u64, u32) i32 GetQueryPoolResults;
  fun(raw*, u32, VkClearAttachment*, u32, VkClearRect*) void CmdClearAttachments;
  fun(raw*, u64, u32, VkComputePipelineCreateInfo*, raw*, u64*) i32 CreateComputePipelines;
  fun(raw*, VkPipelineCacheCreateInfo*, raw*, u64*) i32 CreatePipelineCache;
  fun(raw*, u64, u64*, raw*) i32  GetPipelineCacheData;
  fun(raw*, u64, raw*) void       DestroyPipelineCache;
  fun(raw*, u32, u32, u32) void   CmdDispatch;
  fun(raw*, u64, u64, u64, u32) void CmdFillBuffer;
  fun(raw*, u64, u64, u32, VkBufferCopy*) void CmdCopyBuffer;
  fun(raw*, u64, u32, f32*, u32, VkImageSubresourceRange*) void CmdClearColorImage;
  fun(raw*, VkImageCreateInfo*, raw*, u64*) i32 CreateImage;
  fun(raw*, u64, raw*) void       DestroyImage;
  fun(raw*, u64, VkMemoryRequirements*) void GetImageMemoryRequirements;
  fun(raw*, u64, u64, u64) i32    BindImageMemory;
  fun(raw*, u64, u64, u32, u32, VkBufferImageCopy*) void CmdCopyBufferToImage;
  fun(raw*, u64, u32, u64, u32, u32, VkImageBlit*, u32) void CmdBlitImage;
  fun(raw*, u64, u32, u64, u32, u32, VkImageCopy*) void CmdCopyImage;
  fun(raw*, VkSamplerCreateInfo*, raw*, u64*) i32 CreateSampler;
  fun(raw*, u64, raw*) void       DestroySampler;
  fun(raw*, VkDescriptorSetLayoutCreateInfo*, raw*, u64*) i32 CreateDescriptorSetLayout;
  fun(raw*, u64, raw*) void       DestroyDescriptorSetLayout;
  fun(raw*, VkDescriptorPoolCreateInfo*, raw*, u64*) i32 CreateDescriptorPool;
  fun(raw*, u64, raw*) void       DestroyDescriptorPool;
  fun(raw*, VkDescriptorSetAllocateInfo*, u64*) i32 AllocateDescriptorSets;
  fun(raw*, u64, u32, u64*) i32   FreeDescriptorSets;
  fun(raw*, u32, VkWriteDescriptorSet*, u32, raw*) void UpdateDescriptorSets;
  fun(raw*, u32, u64, u32, u32, u64*, u32, u32*) void CmdBindDescriptorSets;
  fun(raw*) i32                   QueueWaitIdle;
  fun(raw*, u64, u32, raw**) void FreeCommandBuffers;
}
```

The loader library and every Vulkan function Whirlwind calls, named as
Vulkan names them without the `vk`.

### Vk.instance_proc

```fun
pub instance_proc(raw* instance, str name, num* missing) raw*
```

The address of `name` for `instance`, counting it in `missing` when
absent.

### Vk.device_proc

```fun
pub device_proc(raw* device, str name, num* missing) raw*
```

### Vk.load_instance

```fun
pub load_instance(raw* inst) num
```

Looks up the instance functions. Returns how many were missing.

### Vk.load_device

```fun
pub load_device(raw* dev) num
```

Looks up the device functions. Returns how many were missing.

### Vk.load_mesh

```fun
pub load_mesh(raw* dev) num
```

Looks up the function drawing with mesh shaders, for a device made
with them. Returns how many were missing.

### Vk.load_ray

```fun
pub load_ray(raw* dev) num
```

Looks up the functions building and tracing acceleration structures,
for a device made with ray queries. Returns how many were missing.

## moltenvk_library

```fun
pub fun moltenvk_library() str
```

Where MoltenVK is, from the engine's own directory. Only macOS needs it.

## vk_load

```fun
pub fun vk_load(Vk* vk) Result<flag, str>
```

Opens the Vulkan loader and looks up the functions that need no
instance. Fails with a message when there is no Vulkan on this machine.
