import XCTest
@testable import CoreModule

final class CoreModuleTests: XCTestCase {
    
    func testGenerateId() {
        let id = CoreUtils.generateId()
        XCTAssertTrue(id.hasPrefix("native-"))
    }
    
    func testFormatTimestamp() {
        let result = CoreUtils.formatTimestamp(millis: 1234567890)
        XCTAssertEqual(result, "Time: 1234567890")
    }
    
    func testCoreResultSuccess() {
        let result: CoreResult<String> = .success("test")
        XCTAssertTrue(result.isSuccess)
        XCTAssertFalse(result.isLoading)
        XCTAssertFalse(result.isError)
        XCTAssertEqual(result.data, "test")
    }
    
    func testCoreResultLoading() {
        let result: CoreResult<String> = .loading
        XCTAssertTrue(result.isLoading)
        XCTAssertFalse(result.isSuccess)
        XCTAssertNil(result.data)
    }
    
    func testCoreResultError() {
        let result: CoreResult<String> = .error("Something went wrong")
        XCTAssertTrue(result.isError)
        XCTAssertEqual(result.errorMessage, "Something went wrong")
    }
}
