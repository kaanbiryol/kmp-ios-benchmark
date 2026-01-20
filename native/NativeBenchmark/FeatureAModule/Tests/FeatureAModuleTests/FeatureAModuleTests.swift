import XCTest
@testable import FeatureAModule

final class FeatureAModuleTests: XCTestCase {
    
    func testProcessUser() {
        let result = FeatureA.processUser(userId: "test-user")
        
        XCTAssertTrue(result.isSuccess)
        XCTAssertNotNil(result.data)
        XCTAssertEqual(result.data?.id, "test-user")
        XCTAssertEqual(result.data?.name, "User test-user")
    }
    
    func testUserDataEquality() {
        let user1 = UserData(id: "1", name: "Test", createdAt: "Time: 123")
        let user2 = UserData(id: "1", name: "Test", createdAt: "Time: 123")
        
        XCTAssertEqual(user1, user2)
    }
}
