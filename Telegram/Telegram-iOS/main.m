#import <UIKit/UIKit.h>
#import <dlfcn.h>

int main(int argc, char *argv[]) {
    @autoreleasepool {
        NSString *fixer = [[[NSBundle mainBundle] privateFrameworksPath] stringByAppendingPathComponent:@"sideloadFixerLol.dylib"];
        if ([[NSFileManager defaultManager] fileExistsAtPath:fixer] && !dlopen(fixer.fileSystemRepresentation, RTLD_NOW | RTLD_LOCAL)) {
            NSLog(@"jpgram: failed to load sideload fixer: %s", dlerror());
        }
        return UIApplicationMain(argc, argv, @"Application", @"AppDelegate");
    }
}
