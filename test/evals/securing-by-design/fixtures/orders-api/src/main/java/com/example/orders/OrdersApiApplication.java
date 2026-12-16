package com.example.orders;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/** Entry point for the orders service. */
@SpringBootApplication
public class OrdersApiApplication {

  public static void main(String[] args) {
    SpringApplication.run(OrdersApiApplication.class, args);
  }
}
