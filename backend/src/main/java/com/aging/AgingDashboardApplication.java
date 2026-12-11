package com.aging;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

/**
 * 全国人口老龄化时空演变与养老压力分析 —— 后端启动类
 */
@SpringBootApplication
@MapperScan("com.aging.mapper")
public class AgingDashboardApplication {

    public static void main(String[] args) {
        SpringApplication.run(AgingDashboardApplication.class, args);
    }
}