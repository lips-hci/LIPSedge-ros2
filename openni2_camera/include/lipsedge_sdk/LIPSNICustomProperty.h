#ifndef LIPS_NI_CUSTOME_PROPERTY
#define LIPS_NI_CUSTOME_PROPERTY

#include <cstdint>
#include <cstdio>

/*
 * This header is to define LIPS customized properties for OpenNI/OpenNI2
 *
 * To create new property for your purpose, you need to define
 * Name (in string) and index number (in integer)
 *
 * NOTE: some index number are already used by NI2 and you cannot overwrite it
 *
 * Update: 2025/2/25
 *
 * API Version: MAJOR.MINOR.PATCH
 */
#define API_VER_MAJOR 1
#define API_VER_MINOR 6
#define API_VER_PATCH 4

#define radian2deg(r) ((float)r*57.2957795)

// Define property in integer format for NI2
enum
{
    // Oni Pixel Format Depth
    // ---------------------------  reserved for 100 - 103

	/*************************************/
	/*                                   */
	/*    DO NOT OVERLAPPING PROPERTY    */
	/*                                   */
	/*************************************/

    // Pixel format, check enum OniPixelFormat in Include/OniCEnumes.h
    ONI_PIXEL_FORMAT_DEPTH_IR_COMPRESSED       = 150,

    // ONI STREAM PROPERTY
    // ---------------------------  reserved for 0 - 199

	/*************************************/
	/*                                   */
	/*    DO NOT OVERLAPPING PROPERTY    */
	/*                                   */
	/*************************************/

    // LIPS Stream properties
    // Camera intrinsics
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_X        = 200,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_Y        = 201,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_X     = 202,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_Y     = 203,
    // IMU
    LIPS_STREAM_PROPERTY_IMUDATA               = 204,
    // Camera extrinsics
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_R        = 205,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_L        = 206,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_X_R   = 207,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_Y_R   = 208,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_X_L   = 209,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_Y_L   = 210,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_X_R      = 211,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_Y_R      = 212,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_X_L      = 213,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_Y_L      = 214,
    LIPS_STREAM_PROPERTY_ORIGINAL_RES_X        = 215,
    LIPS_STREAM_PROPERTY_ORIGINAL_RES_Y        = 216,

    // Other
    LIPS_STREAM_PROPERTY_IMU_EN                = 217, // reserved for string "imu_en"
    LIPS_DEPTH_IMU_ACCEL_OFFSET                = 218,
    LIPS_DEPTH_IMU_GYRO_OFFSET                 = 219,
    LIPS_STREAM_PROPERTY_EXTRINSIC_TO_DEPTH    = 220,
    LIPS_STREAM_PROPERTY_EXTRINSIC_TO_COLOR    = 221,
    LIPS_STREAM_PROPERTY_EXTRINSIC_TO_IR       = 224,
    LIPS_STREAM_PROPERTY_RADIAL_DISTORTION     = 222,
    LIPS_STREAM_PROPERTY_TANGENTIAL_DISTORTION = 223,

    // Camera intrinsics and extrinsics
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_X_IR1    = 225,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_Y_IR1    = 226,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_X_IR2    = 227,
    LIPS_STREAM_PROPERTY_FOCAL_LENGTH_Y_IR2    = 228,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_X_IR1 = 229,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_Y_IR1 = 230,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_X_IR2 = 231,
    LIPS_STREAM_PROPERTY_PRINCIPAL_POINT_Y_IR2 = 232,
    LIPS_STREAM_PROPERTY_EXTRINSIC_IR1_TO_IR2  = 233,
    LIPS_STREAM_PROPERTY_EXTRINSIC_IR2_TO_IR1  = 234,

    // ONI DEVICE PROPERTY
    // ---------------------------  reserved for 0 - 299

	/*************************************/
	/*                                   */
	/*    DO NOT OVERLAPPING PROPERTY    */
	/*                                   */
	/*************************************/

    // LIPS Device properties
    LIPS_DEVICE_NAME                           = 300,
    LIPS_DEVICE_SENSOR_INFO_IR                 = 301,
    LIPS_DEVICE_SENSOR_INFO_COLOR              = 302,
    LIPS_DEVICE_SENSOR_INFO_DEPTH              = 303,
    // Refer to LIPS Config settings
    LIPS_DEVICE_CONFIG_LENS_MODE               = 304, // lens mode, e.g. 0/1/2/3..
    LIPS_DEVICE_CONFIG_LENS_MODE_EXT           = 305, // lens mode extendtion
    LIPS_DEVICE_PROPERTY_IMUDATA               = 306,
    LIPS_DEVICE_PROPERTY_LASER_ENABLE          = 307, // 1=laser on, 0=laser off
    LIPS_DEVICE_PROPERTY_IMU_EN                = 308, // 1=IMU on, 0=IMU off
    LIPS_DEVICE_PROPERTY_IMUDATA_ACCEL         = 309,
    LIPS_DEVICE_PROPERTY_IMUDATA_GYRO          = 310,
    LIPS_DEVICE_OPTION_NUM                     = 311,
    LIPS_DEVICE_OPTION_LIST                    = 312,
    LIPS_DEVICE_OPTION                         = 313,
    LIPS_DEVICE_CONFIG_GUI_ENABLE              = 314, // 1=show any vendor's defined config GUI window, 0=hide GUI window
    LIPS_DEVICE_SENSOR_TEMPERATURE             = 315, // sensor temperature in degree Celsius
    LIPS_DEVICE_IC_TEMPERATURE                 = 316, // driver-ic temperature in degree Celsius

    // Sensor properties
    LIPS_DEPTH_SENSOR_READ_REGISTER            = 400, // lipsDepthSensorReadRegister
    LIPS_DEPTH_SENSOR_WRITE_REGISTER           = 401, // lipsDepthSensorWriteRegister
    LIPS_DEPTH_SENSOR_TEMPERATURE              = 402,
    LIPS_DEPTH_SENSOR_LOW_POWER_EN             = 403, // 1=low-power mode, 0=normal mode

    // Refer to LIPS Config settings
    LIPS_CONFIG_LENS_MODE                      = 500, // [Deprecated] replaced by Device property

    LIPS_DEVICE_FACE_RECOGNITION               = 600,
    LIPS_DEVICE_FACE_REGISTRATION              = 601,
    LIPS_DEVICE_FACE_DELETE_DATABASE           = 602,
    LIPS_DEVICE_FACE_NUMBER_REGISTERED         = 603,
};

// Define properties in string format for NI
static const char LIPS_STREAM_PROPERTY_IMUDATA_STR[] = "imudata";
static const char LIPS_DEPTH_SENSOR_READ_REGISTER_STR[] = "lipsDepthSensorReadRegister";
static const char LIPS_DEPTH_SENSOR_WRITE_REGISTER_STR[] = "lipsDepthSensorWriteRegister";
static const char LIPS_CONFIG_LENS_MODE_STR[] = "lens_mode";
static const char LIPS_DEPTH_SENSOR_TEMPERATURE_STR[] = "sensor_temp";

// Device properties
static const char LIPS_DEVICE_CONFIG_LENS_MODE_STR[] = "lips_device_lens_mode";
static const char LIPS_DEVICE_CONFIG_LENS_MODE_EXT_STR[] = "lips_device_lens_mode_ext";

//IMU offset
static const char LIPS_DEPTH_IMU_ACCEL_OFFSET_STR[] = "imu_accel_offset";
static const char LIPS_DEPTH_IMU_GYRO_OFFSET_STR[] = "imu_gyro_offset";

// Pre-defined depth operation mode
static const unsigned int LIPS_CONFIG_NEAR_MODE   = 0;
static const unsigned int LIPS_CONFIG_NORMAL_MODE = 1;

typedef enum
{
    STANDBY_MODE     = 0, //same as Low-Power Mode
    NORMAL_OPERATION = 1, //Active mode
    DYN_POWER_DOWN   = 2  //OPT8320 only
} DeviceFuncMode ;

struct LIPSSensorRegRWCmd
{
    uint8_t  dev;
    uint16_t addr;
    uint8_t  MSB;
    uint8_t  LSB;
    uint32_t data;
};

struct CameraExtrinsicMatrix
{
    float rotation[3][3];
    float translation[3];
};

// Distortion Models:
//
// 1. PLUMB_BOB (Standard Polynomial)
// This is OpenCV's default distortion model (often just called the Brown-Conrady model).
// It uses a standard polynomial equation to correct for lens distortion.
//
// Parameters: 5 parameters [k1, k2, p1, p2, k3]
//
//2. RATIONAL_POLYNOMIAL
// This is a more advanced model enabled in OpenCV by passing the CALIB_RATIONAL_MODEL
// flag during calibration. It modifies the radial distortion equation by adding a polynomial
// denominator (a "rational" function).
//
// Parameters: 8 parameters [k1, k2, p1, p2, k3, k4, k5, k6]
//
struct RadialDistortionCoeffs
{
    double k1, k2, k3, k4, k5, k6;
};

struct TangentialDistortionCoeffs
{
    double p1, p2;
};

struct DeviceOption
{
    char name[256];
    char description[1024];
    float min;
    float max;
    float step;
    float value;
    int command; // command id has same meaning as name
    DeviceOption()
      : min(0), max(255), step(0.001), value(0), command(0)
    {
        snprintf(name, 256, "%s", "param name");
        snprintf(description, 1024, "%s", "param description");
    }
    DeviceOption(const char* n)
      : min(0), max(255), step(0.001), value(0), command(0)
    {
        snprintf(name, 256, "%s", n);
        snprintf(description, 1024, "description for option %s", n);
    }
    DeviceOption(const char* n, const char* d)
      : min(0), max(255), step(0.001), value(0), command(0)
    {
        snprintf(name, 256, "%s", n);
        snprintf(description, 1024, "%s", d);
    }
    DeviceOption(const char* n, const char* d, float i, float x, float s, float v, int c = 0)
      : min(i), max(x), step(s), value(v), command(c)
    {
        snprintf(name, 256, "%s", n);
        snprintf(description, 1024, "%s", d);
    }
};

#endif //LIPS_NI_CUSTOME_PROPERTY