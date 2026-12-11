package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 分省养老机构与床位（2018Q4—2022Q1，10 期）
 */
@Data
@TableName("fact_elderly_care")
public class FactElderlyCare {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 行政区划代码 */
    private Long regionAdcode;

    /** 地区名 */
    private String regionName;

    /** 期次（如 2020Q4） */
    private String period;

    /** 年份 */
    private Integer year;

    /** 季度 */
    private Integer quarter;

    /** 养老机构数（个） */
    private Integer careInstitutions;

    /** 养老机构床位数（张） */
    private Integer careBeds;

    /** 来源标识 */
    private String dataSource;
}