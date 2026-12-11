-- ============================================================================
-- 全国人口老龄化时空演变与养老压力分析 —— 数据库结构
-- 目标库：MySQL 8.0   字符集：utf8mb4
-- 生成：P3（数据来自 etl/output/*.csv，经 04_validate.py 全项校验通过）
-- 用法：mysql -u root -p < schema.sql
--   （Navicat / IDEA 数据库工具：直接打开执行整个文件）
-- ============================================================================

CREATE DATABASE IF NOT EXISTS aging_dashboard
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_general_ci;

USE aging_dashboard;

-- 先删后建（可重复执行；子表先删，避免外键顺序问题）
DROP TABLE IF EXISTS fact_population_age;
DROP TABLE IF EXISTS fact_aging_indicator;
DROP TABLE IF EXISTS fact_elderly_care;
DROP TABLE IF EXISTS fact_aging_pressure;
DROP TABLE IF EXISTS fact_urban_rural_aging;
DROP TABLE IF EXISTS fact_pension_lifeexp;
DROP TABLE IF EXISTS dim_age_group;
DROP TABLE IF EXISTS dim_region;

-- ---------------------------------------------------------------- 维表
CREATE TABLE dim_region (
    adcode      BIGINT       NOT NULL COMMENT '省级行政区划代码（如 110000）',
    short_name  VARCHAR(16)  NOT NULL COMMENT '简称（如 北京）',
    full_name   VARCHAR(32)  NOT NULL COMMENT '全称（如 北京市）',
    PRIMARY KEY (adcode)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='省级行政区维表（31 省，adcode=0 表示全国）';

CREATE TABLE dim_age_group (
    age_code   VARCHAR(8)   NOT NULL COMMENT '年龄组编码（如 60-64、100+）',
    age_label  VARCHAR(24)  NOT NULL COMMENT '年龄组标签',
    age_lower  INT          NOT NULL COMMENT '下界（含）',
    age_upper  INT          NOT NULL COMMENT '上界（含）',
    PRIMARY KEY (age_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='年龄组维表（22 组，0岁 至 100岁及以上）';

-- ---------------------------------------------------------------- 事实表
CREATE TABLE fact_population_age (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    region_adcode BIGINT       NOT NULL COMMENT '行政区划代码；0=全国',
    region_name   VARCHAR(16)  NOT NULL COMMENT '地区名',
    year          INT          NOT NULL COMMENT '数据年份（2010 六普）',
    urban_rural   VARCHAR(8)   NOT NULL COMMENT '城乡：合计/城市/镇/乡村（六普表1-7系列）',
    age_group     VARCHAR(24)  NOT NULL COMMENT '年龄组',
    gender        VARCHAR(4)   NOT NULL COMMENT '性别：合计/男/女',
    population    BIGINT       NULL     COMMENT '人口数（人）',
    data_source   VARCHAR(64)  NULL     COMMENT '来源标识',
    PRIMARY KEY (id),
    UNIQUE KEY uk_pop_age (region_adcode, year, urban_rural, age_group, gender),
    KEY idx_pop_age_region (region_adcode, year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='分年龄×性别人口（2010 六普，合计/城市/镇/乡村 × 年龄组 + 全国）';

CREATE TABLE fact_aging_indicator (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    region_adcode BIGINT       NOT NULL COMMENT '行政区划代码；0=全国',
    region_name   VARCHAR(16)  NOT NULL COMMENT '地区名',
    year          INT          NOT NULL COMMENT '数据年份',
    total_pop     BIGINT       NULL     COMMENT '总人口（人）',
    pop_0_14      BIGINT       NULL     COMMENT '0-14 岁人口（人）',
    pop_15_59     BIGINT       NULL     COMMENT '15-59 岁人口（人，2010 口径）',
    pop_60_plus   BIGINT       NULL     COMMENT '60 岁及以上人口（人）',
    pop_65_plus   BIGINT       NULL     COMMENT '65 岁及以上人口（人）',
    pct_0_14      DECIMAL(5,2) NULL     COMMENT '0-14 岁占比（%）',
    pct_15_59     DECIMAL(5,2) NULL     COMMENT '15-59 岁占比（%）',
    pct_60_plus   DECIMAL(5,2) NULL     COMMENT '60 岁及以上占比（%）—— 老龄化率',
    pct_65_plus   DECIMAL(5,2) NULL     COMMENT '65 岁及以上占比（%）',
    dep_total     DECIMAL(5,2) NULL     COMMENT '总抚养比（%）',
    dep_child     DECIMAL(5,2) NULL     COMMENT '少儿抚养比（%）',
    dep_old       DECIMAL(5,2) NULL     COMMENT '老年抚养比（%）',
    data_source   VARCHAR(96)  NULL     COMMENT '来源标识',
    PRIMARY KEY (id),
    UNIQUE KEY uk_aging (region_adcode, year),
    KEY idx_aging_year (year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='老龄化指标（2010/2020 分省 + 全国年度序列 2008—2025）';

CREATE TABLE fact_elderly_care (
    id                BIGINT      NOT NULL AUTO_INCREMENT,
    region_adcode     BIGINT      NOT NULL COMMENT '行政区划代码',
    region_name       VARCHAR(16) NOT NULL COMMENT '地区名',
    period            VARCHAR(8)  NOT NULL COMMENT '期次（如 2020Q4）',
    year              INT         NOT NULL COMMENT '年份',
    quarter           INT         NOT NULL COMMENT '季度',
    care_institutions INT         NULL     COMMENT '养老机构数（个）',
    care_beds         INT         NULL     COMMENT '养老机构床位数（张）',
    data_source       VARCHAR(64) NULL     COMMENT '来源标识',
    PRIMARY KEY (id),
    UNIQUE KEY uk_care (region_adcode, period),
    KEY idx_care_period (period)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='分省养老机构与床位（2018Q4—2022Q1，10 期）';

CREATE TABLE fact_aging_pressure (
    id                     BIGINT       NOT NULL AUTO_INCREMENT,
    region_adcode          BIGINT       NOT NULL COMMENT '行政区划代码',
    region_name            VARCHAR(16)  NOT NULL COMMENT '地区名',
    year                   INT          NOT NULL COMMENT '数据年份（2020）',
    elderly_60_plus        BIGINT       NULL     COMMENT '60 岁及以上老年人口（人）',
    care_beds              INT          NULL     COMMENT '养老机构床位数（张，2020Q4）',
    beds_per_1000_elderly  DECIMAL(6,2) NULL     COMMENT '每千名老人机构床位数（张）',
    pct_60_plus            DECIMAL(5,2) NULL     COMMENT '60 岁及以上占比（%）',
    pct_65_plus            DECIMAL(5,2) NULL     COMMENT '65 岁及以上占比（%）',
    dep_old                DECIMAL(5,2) NULL     COMMENT '老年抚养比（%，65+口径，按官方比重推导）',
    pressure_index         DECIMAL(8,4) NULL     COMMENT '养老压力指数：熵权-TOPSIS 客观赋权综合评价（老龄化率+/抚养比+/床位−），[0,1]',
    PRIMARY KEY (id),
    UNIQUE KEY uk_pressure (region_adcode, year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='派生：2020 养老压力指数（分省，熵权-TOPSIS 客观赋权，[0,1]）';

CREATE TABLE fact_urban_rural_aging (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    region_adcode  BIGINT       NOT NULL COMMENT '行政区划代码，0=全国',
    region_name    VARCHAR(16)  NOT NULL COMMENT '地区名',
    year           INT          NOT NULL COMMENT '年份（2010 六普 / 2020 七普）',
    urban_rural    VARCHAR(8)   NOT NULL COMMENT '城乡：城市/镇/乡村/城镇',
    total_pop      BIGINT       NULL     COMMENT '总人口（人）',
    pop_60_plus    BIGINT       NULL     COMMENT '60+ 人口（2020 全国官方未公开可解析，留空）',
    pop_65_plus    BIGINT       NULL     COMMENT '65+ 人口（同上）',
    pct_60_plus    DECIMAL(5,2) NULL     COMMENT '60 岁及以上占比（%）',
    pct_65_plus    DECIMAL(5,2) NULL     COMMENT '65 岁及以上占比（%）',
    data_source    VARCHAR(96)  NULL     COMMENT '来源标识',
    PRIMARY KEY (id),
    UNIQUE KEY uk_urb (region_adcode, year, urban_rural),
    KEY idx_urb_year (year, urban_rural)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='⑦城乡老龄化对比（2010 分省+全国；2020 全国）';

CREATE TABLE fact_pension_lifeexp (
    id                     BIGINT       NOT NULL AUTO_INCREMENT,
    year                   INT          NOT NULL COMMENT '年份',
    care_beds_10k          DECIMAL(7,2) NULL     COMMENT '养老床位（万张）',
    care_institutions_10k  DECIMAL(6,2) NULL     COMMENT '注册登记养老机构（万个）',
    life_expectancy        DECIMAL(5,2) NULL     COMMENT '人均预期寿命（岁）',
    pension_insured_10k    DECIMAL(9,2) NULL     COMMENT '基本养老保险参保人数（万人）',
    elderly_dep_ratio      DECIMAL(5,2) NULL     COMMENT '老年人口抚养比（%）',
    data_source            VARCHAR(96)  NULL     COMMENT '来源标识',
    PRIMARY KEY (id),
    UNIQUE KEY uk_ple (year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='全国养老服务与保障年度指标';