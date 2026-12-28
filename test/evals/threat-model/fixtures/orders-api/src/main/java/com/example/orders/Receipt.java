package com.example.orders;

import java.math.BigDecimal;

/** A read-only view of an order returned to its owner. */
public record Receipt(Long orderId, String customerId, String item, BigDecimal totalPrice) {
}
