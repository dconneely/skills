package com.example.orders;

import java.math.BigDecimal;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Seeds a few sample orders on startup so the API has data to return. */
@Configuration
public class DataInitializer {

  @Bean
  public CommandLineRunner seedOrders(OrderRepository orderRepository) {
    return args -> {
      orderRepository.save(new Order("customer-1", "COMPLETED", "Desk lamp", new BigDecimal("29.95")));
      orderRepository.save(new Order("customer-2", "PENDING", "Notebook set", new BigDecimal("12.40")));
      orderRepository.save(new Order("customer-1", "SHIPPED", "USB cable", new BigDecimal("8.99")));
    };
  }
}
