import XCTest
@testable import FeatureBModule

final class FeatureBModuleTests: XCTestCase {
    
    func testCreateOrder() {
        let result = FeatureB.createOrder(userId: "test-user", items: ["Item 1", "Item 2"])
        
        XCTAssertTrue(result.isSuccess)
        XCTAssertNotNil(result.data)
        XCTAssertEqual(result.data?.items.count, 2)
        XCTAssertEqual(result.data?.user.id, "test-user")
    }
    
    func testOrderTotal() {
        let result = FeatureB.createOrder(userId: "user", items: ["A", "B", "C"])
        
        XCTAssertEqual(result.data?.total, 29.97, accuracy: 0.01)
    }
    
    func testFormattedTotal() {
        let result = FeatureB.createOrder(userId: "user", items: ["A"])
        
        XCTAssertEqual(result.data?.formattedTotal, "9.99")
    }
}
