package com.example.orders;

import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** REST endpoints for orders. */
@RestController
@RequestMapping("/orders")
public class OrderController {

  private static final Logger log = LoggerFactory.getLogger(OrderController.class);

  private final OrderRepository orderRepository;

  public OrderController(OrderRepository orderRepository) {
    this.orderRepository = orderRepository;
  }

  @GetMapping
  public List<Order> listOrders() {
    return orderRepository.findAll();
  }

  @GetMapping("/{id}")
  public Order getOrder(@PathVariable Long id) {
    Order order = orderRepository.findById(id)
        .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    log.info("Returning order {}", order);
    return order;
  }

  @GetMapping("/{id}/receipt")
  public Receipt getReceipt(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
    Order order = orderRepository.findById(id)
        .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    if (!order.getCustomerId().equals(jwt.getSubject())) {
      throw new ResponseStatusException(HttpStatus.NOT_FOUND);
    }
    return new Receipt(order.getId(), order.getCustomerId(), order.getItem(), order.getTotalPrice());
  }

  @PutMapping("/{id}")
  public Order updateOrder(@PathVariable Long id, @RequestBody Order order) {
    order.setId(id);
    log.info("Updating order {}", order);
    return orderRepository.save(order);
  }
}
