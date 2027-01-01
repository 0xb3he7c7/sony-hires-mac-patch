// Sony Hi-Res Audio Player 1.2.7 / TA-ZH1ES, x86_64.
#import <CoreAudio/CoreAudio.h>
#import <Foundation/Foundation.h>
#import <IOKit/IOCFPlugIn.h>
#import <IOKit/usb/IOUSBLib.h>
#import <objc/runtime.h>

static void (*lookup)(id, SEL, NSString *, int *, int *);
static void (*search)(id, SEL);

static unsigned location(NSString *uid) {
    unsigned loc = 0;
    int end = 0;
    const char *s = uid.UTF8String;
    if (!s || sscanf(s, "AppleUSBAudioEngine:Sony Corporation:TA-ZH1ES:%8x:1%n", &loc, &end) != 1 ||
        !end || s[end])
        return 0;
    return loc;
}

static void identify(id obj, SEL sel, NSString *uid, int *vid, int *pid) {
    lookup(obj, sel, uid, vid, pid);
    if (vid && pid && (*vid == -1 || *pid == -1) && location(uid)) {
        *vid = 0x054c;
        *pid = 0x0bda;
    }
}

static IOUSBInterfaceInterface **audioControl(unsigned loc) {
    io_iterator_t iter = 0;
    if (IOServiceGetMatchingServices(0, IOServiceMatching("IOUSBHostInterface"), &iter))
        return NULL;
    io_service_t service = 0;
    IOUSBInterfaceInterface **result = NULL;
    while (!result && (service = IOIteratorNext(iter))) {
        CFMutableDictionaryRef props = NULL;
        if (!IORegistryEntryCreateCFProperties(service, &props, NULL, 0)) {
            NSDictionary *d = (NSDictionary *)props;
            if ([d[@"idVendor"] unsignedIntValue] == 0x054c &&
                [d[@"idProduct"] unsignedIntValue] == 0x0bda &&
                [d[@"locationID"] unsignedIntValue] == loc && [d[@"bInterfaceClass"] intValue] == 1 &&
                [d[@"bInterfaceSubClass"] intValue] == 1 && d[@"bInterfaceNumber"] &&
                [d[@"bInterfaceNumber"] intValue] == 0) {
                IOCFPlugInInterface **plug = NULL;
                SInt32 score = 0;
                if (IOCreatePlugInInterfaceForService(service, kIOUSBInterfaceUserClientTypeID,
                                                      kIOCFPlugInInterfaceID, &plug, &score) == 0) {
                    (*plug)->QueryInterface(plug, CFUUIDGetUUIDBytes(kIOUSBInterfaceInterfaceID),
                                            (void **)&result);
                    (*plug)->Release(plug);
                }
            }
            CFRelease(props);
        }
        IOObjectRelease(service);
    }
    IOObjectRelease(iter);
    return result;
}

static void findInterface(id obj, SEL sel) {
    search(obj, sel);
    Ivar iv = class_getInstanceVariable([obj class], "if_if_");
    if (!iv)
        return;
    IOUSBInterfaceInterface ***slot = (void *)((char *)obj + ivar_getOffset(iv));
    if (*slot)
        return;
    UInt32 dev = [[obj valueForKey:@"dev_id"] unsignedIntValue];
    AudioObjectPropertyAddress a = {kAudioDevicePropertyDeviceUID, kAudioObjectPropertyScopeGlobal, 0};
    CFStringRef uid = NULL;
    UInt32 len = sizeof uid;
    if (AudioObjectGetPropertyData(dev, &a, 0, NULL, &len, &uid) || !uid)
        return;
    unsigned loc = location((NSString *)uid);
    CFRelease(uid);
    // AudioOutputContext releases its interface when closing the device.
    if (loc)
        *slot = audioControl(loc);
}

@interface ZHDeviceCompatibility : NSObject
@end
@implementation ZHDeviceCompatibility
+ (void)load {
    Class ctx = objc_getClass("AudioOutputContext");
    Method usb = class_getInstanceMethod(ctx, @selector(searchInterface));
    Method ids = class_getClassMethod(objc_getClass("AudioDevice"), @selector(getVidPid:vid:pid:));
    if (!usb || !ids || !class_getInstanceVariable(ctx, "if_if_") ||
        strcmp(method_getTypeEncoding(usb), "v16@0:8") ||
        strcmp(method_getTypeEncoding(ids), "v40@0:8@16^i24^i32")) {
        NSLog(@"TA-ZH1ES: unsupported AudioToolkit version");
        return;
    }
    search = (void *)method_setImplementation(usb, (IMP)findInterface);
    lookup = (void *)method_setImplementation(ids, (IMP)identify);
}
@end
