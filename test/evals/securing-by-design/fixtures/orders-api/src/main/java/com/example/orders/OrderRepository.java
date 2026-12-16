package com.example.orders;

import org.springframework.data.jpa.repository.JpaRepository;

/** Spring Data repository for orders. */
public interface OrderRepository extends JpaRepository<Order, Long> {
}
